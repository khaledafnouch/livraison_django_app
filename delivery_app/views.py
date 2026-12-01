import json
import uuid
from decimal import Decimal, InvalidOperation
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Driver, Order, OrderItem, Product, Vendor, Zone


def _get_default_driver():
    driver = Driver.objects.prefetch_related("selected_zones").first()
    if not driver:
        driver = Driver.objects.create(
            full_name="موصّل افتراضي",
            phone="50000000",
            vehicle_type="moto",
            is_online=True,
        )
    return driver


def _get_default_vendor():
    vendor = Vendor.objects.select_related("zone").first()
    if not vendor:
        zone = Zone.objects.first()
        vendor = Vendor.objects.create(
            store_name="متجر المزود الرئيسي",
            phone="20000000",
            zone=zone,
            is_open=True,
        )
    return vendor


def home_view(request):
    zones = Zone.objects.filter(is_active=True)
    vendors = Vendor.objects.filter(is_open=True).select_related("zone")
    products = Product.objects.filter(is_available=True, vendor__is_open=True).select_related("vendor", "vendor__zone")
    recent_orders = Order.objects.select_related("vendor", "zone", "driver")[:6]
    return render(
        request,
        "delivery_app/home.html",
        {
            "zones": zones,
            "vendors": vendors,
            "products": products,
            "recent_orders": recent_orders,
        },
    )


def switch_role_view(request, role):
    if role not in ("client", "vendor", "driver"):
        role = "client"
    request.session["active_role"] = role
    if role == "vendor":
        return redirect("delivery_app:vendor_portal")
    if role == "driver":
        return redirect("delivery_app:driver_portal")
    return redirect("delivery_app:client_portal")


def client_portal_view(request):
    request.session["active_role"] = "client"
    zones = Zone.objects.filter(is_active=True)
    selected_zone_id = request.GET.get("zone", "")
    selected_vendor_id = request.GET.get("vendor", "")

    products_qs = Product.objects.filter(is_available=True, vendor__is_open=True).select_related("vendor", "vendor__zone")
    if selected_zone_id.isdigit():
        products_qs = products_qs.filter(vendor__zone_id=int(selected_zone_id))
    if selected_vendor_id.isdigit():
        products_qs = products_qs.filter(vendor_id=int(selected_vendor_id))

    vendors = Vendor.objects.filter(is_open=True).select_related("zone")
    orders = Order.objects.select_related("vendor", "zone", "driver").prefetch_related("items")[:15]

    zones_json = [
        {
            "id": z.id,
            "name": z.name,
            "delivery_fee": str(z.delivery_fee),
            "lat": float(z.center_lat),
            "lng": float(z.center_lng),
        }
        for z in zones
    ]

    return render(
        request,
        "delivery_app/client_portal.html",
        {
            "zones": zones,
            "vendors": vendors,
            "products": products_qs,
            "orders": orders,
            "selected_zone_id": selected_zone_id,
            "selected_vendor_id": selected_vendor_id,
            "zones_json": json.dumps(zones_json),
        },
    )


@require_POST
def api_create_order(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات الطلب غير صالحة"}, status=400)

    client_name = (payload.get("client_name") or "").strip()
    client_phone = (payload.get("client_phone") or "").strip()
    delivery_address = (payload.get("delivery_address") or "").strip()
    zone_id = payload.get("zone_id")
    items_data = payload.get("items") or []

    if not client_name or not client_phone:
        return JsonResponse({"ok": False, "error": "يرجى إدخال اسم الحريف ورقم الهاتف"}, status=400)

    if not items_data:
        return JsonResponse({"ok": False, "error": "السلة فارغة؛ اختر منتجاً واحداً على الأقل"}, status=400)

    try:
        lat = Decimal(str(payload.get("delivery_lat")))
        lng = Decimal(str(payload.get("delivery_lng")))
    except (InvalidOperation, TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "إحداثيات GPS غير صحيحة"}, status=400)

    zone = Zone.objects.filter(id=zone_id, is_active=True).first() if zone_id else Zone.objects.filter(is_active=True).first()
    delivery_fee = zone.delivery_fee if zone else Decimal("5.00")

    product_ids = [int(i["product_id"]) for i in items_data if str(i.get("product_id", "")).isdigit() and int(i.get("quantity", 0)) > 0]
    products_map = {p.id: p for p in Product.objects.filter(id__in=product_ids, is_available=True).select_related("vendor")}

    if not products_map:
        return JsonResponse({"ok": False, "error": "المنتجات المختارة غير متاحة حالياً"}, status=400)

    first_product = next(iter(products_map.values()))
    vendor = first_product.vendor

    subtotal = Decimal("0.00")
    order_lines = []
    for raw_item in items_data:
        pid = int(raw_item.get("product_id", 0))
        qty = int(raw_item.get("quantity", 0))
        prod = products_map.get(pid)
        if prod and qty > 0 and prod.vendor_id == vendor.id:
            line_total = prod.price * qty
            subtotal += line_total
            order_lines.append((prod, qty, line_total))

    if not order_lines:
        return JsonResponse({"ok": False, "error": "تعذّر تجهيز عناصر الطلب"}, status=400)

    order_code = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    order = Order.objects.create(
        order_code=order_code,
        client_name=client_name,
        client_phone=client_phone,
        vendor=vendor,
        zone=zone or vendor.zone,
        delivery_lat=lat,
        delivery_lng=lng,
        delivery_address=delivery_address,
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        total_amount=subtotal + delivery_fee,
        status="pending",
    )

    for prod, qty, line_total in order_lines:
        OrderItem.objects.create(
            order=order,
            product=prod,
            product_name=prod.name,
            unit_price=prod.price,
            quantity=qty,
            line_total=line_total,
        )

    return JsonResponse(
        {
            "ok": True,
            "order_code": order.order_code,
            "total_amount": str(order.total_amount),
            "maps_url": order.google_maps_url(),
        }
    )


def vendor_portal_view(request):
    request.session["active_role"] = "vendor"
    vendors = Vendor.objects.select_related("zone").all()
    selected_vendor_id = request.GET.get("vendor_id")
    if selected_vendor_id and selected_vendor_id.isdigit():
        vendor = get_object_or_404(Vendor, id=int(selected_vendor_id))
    else:
        vendor = _get_default_vendor()

    zones = Zone.objects.filter(is_active=True)
    products = Product.objects.filter(vendor=vendor)
    orders = Order.objects.filter(vendor=vendor).select_related("zone", "driver").prefetch_related("items")

    return render(
        request,
        "delivery_app/vendor_portal.html",
        {
            "vendors": vendors,
            "vendor": vendor,
            "zones": zones,
            "products": products,
            "orders": orders,
            "status_choices": Order.STATUS_CHOICES,
        },
    )


@require_POST
def api_vendor_add_product(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات غير صالحة"}, status=400)

    vendor_id = payload.get("vendor_id")
    vendor = Vendor.objects.filter(id=vendor_id).first() if vendor_id else _get_default_vendor()
    name = (payload.get("name") or "").strip()
    description = (payload.get("description") or "").strip()

    if not name:
        return JsonResponse({"ok": False, "error": "يرجى إدخال اسم السلعة"}, status=400)

    try:
        price = Decimal(str(payload.get("price", "0")))
        stock_qty = int(payload.get("stock_qty", 10))
    except (InvalidOperation, ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "السعر أو الكمية غير صحيحة"}, status=400)

    if price <= 0:
        return JsonResponse({"ok": False, "error": "يجب أن يكون السعر أكبر من صفر"}, status=400)

    product = Product.objects.create(
        vendor=vendor,
        name=name,
        description=description,
        price=price,
        stock_qty=max(0, stock_qty),
        is_available=True,
    )

    return JsonResponse(
        {
            "ok": True,
            "product": {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": str(product.price),
                "stock_qty": product.stock_qty,
                "is_available": product.is_available,
            },
        }
    )


@require_POST
def api_vendor_toggle_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.is_available = not product.is_available
    product.save()
    return JsonResponse({"ok": True, "is_available": product.is_available})


@require_POST
def api_vendor_update_price(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        new_price = Decimal(str(payload.get("price")))
    except (json.JSONDecodeError, InvalidOperation, ValueError, TypeError):
        return JsonResponse({"ok": False, "error": "سعر غير صالح"}, status=400)

    if new_price <= 0:
        return JsonResponse({"ok": False, "error": "السعر يجب أن يكون أكبر من صفر"}, status=400)

    product.price = new_price
    product.save()
    return JsonResponse({"ok": True, "price": str(product.price)})


@require_POST
def api_vendor_update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات غير صالحة"}, status=400)

    new_status = payload.get("status")
    allowed = {"accepted", "preparing", "ready", "cancelled"}
    if new_status not in allowed:
        return JsonResponse({"ok": False, "error": "حالة غير مسموحة للمزود"}, status=400)

    order.status = new_status
    order.save()
    return JsonResponse({"ok": True, "status": order.status, "status_display": order.get_status_display()})


def driver_portal_view(request):
    request.session["active_role"] = "driver"
    driver = _get_default_driver()
    all_zones = Zone.objects.filter(is_active=True)
    selected_zone_ids = list(driver.selected_zones.values_list("id", flat=True))

    available_orders = (
        Order.objects.filter(zone_id__in=selected_zone_ids, driver__isnull=True, status__in=["ready", "accepted", "preparing"])
        .select_related("vendor", "zone")
        .prefetch_related("items")
    )
    my_orders = (
        Order.objects.filter(driver=driver)
        .select_related("vendor", "zone")
        .prefetch_related("items")
    )

    return render(
        request,
        "delivery_app/driver_portal.html",
        {
            "driver": driver,
            "all_zones": all_zones,
            "selected_zone_ids": selected_zone_ids,
            "available_orders": available_orders,
            "my_orders": my_orders,
        },
    )


@require_POST
def api_driver_update_zones(request):
    driver = _get_default_driver()
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات غير صالحة"}, status=400)

    zone_ids = payload.get("zone_ids") or []
    is_online = bool(payload.get("is_online", True))

    valid_ids = [int(z) for z in zone_ids if str(z).isdigit()]
    zones = Zone.objects.filter(id__in=valid_ids, is_active=True)

    driver.selected_zones.set(zones)
    driver.is_online = is_online
    driver.save()

    return JsonResponse(
        {
            "ok": True,
            "is_online": driver.is_online,
            "selected_zone_ids": list(driver.selected_zones.values_list("id", flat=True)),
        }
    )


def api_driver_zone_orders(request):
    driver = _get_default_driver()
    zone_ids = list(driver.selected_zones.values_list("id", flat=True))
    orders = (
        Order.objects.filter(zone_id__in=zone_ids, driver__isnull=True, status__in=["ready", "accepted", "preparing"])
        .select_related("vendor", "zone")
    )
    data = [
        {
            "id": o.id,
            "order_code": o.order_code,
            "client_name": o.client_name,
            "client_phone": o.client_phone,
            "vendor_name": o.vendor.store_name,
            "zone_name": o.zone.name if o.zone else "",
            "delivery_address": o.delivery_address,
            "delivery_lat": str(o.delivery_lat),
            "delivery_lng": str(o.delivery_lng),
            "maps_url": o.google_maps_url(),
            "total_amount": str(o.total_amount),
            "status": o.status,
            "status_display": o.get_status_display(),
        }
        for o in orders
    ]
    return JsonResponse({"ok": True, "orders": data})


@require_POST
def api_driver_accept_order(request, order_id):
    driver = _get_default_driver()
    order = get_object_or_404(Order, id=order_id)
    if order.driver is not None and order.driver != driver:
        return JsonResponse({"ok": False, "error": "هذا الطلب تم قبوله من موصّل آخر"}, status=409)

    order.driver = driver
    if order.status in ("pending", "accepted", "preparing"):
        order.status = "ready"
    order.save()
    return JsonResponse({"ok": True, "order_id": order.id, "status": order.status})


@require_POST
def api_driver_update_order_status(request, order_id):
    driver = _get_default_driver()
    order = get_object_or_404(Order, id=order_id, driver=driver)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات غير صالحة"}, status=400)

    new_status = payload.get("status")
    if new_status not in ("picked_up", "delivered"):
        return JsonResponse({"ok": False, "error": "حالة غير مسموحة للموصّل"}, status=400)

    if new_status == "delivered":
        order.mark_delivered()
    else:
        order.status = new_status
        order.save()

    return JsonResponse({"ok": True, "status": order.status, "status_display": order.get_status_display()})
