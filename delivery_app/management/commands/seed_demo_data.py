from decimal import Decimal
from django.core.management.base import BaseCommand
from delivery_app.models import Zone, Vendor, Product, Driver, Order, OrderItem


class Command(BaseCommand):
    help = "إنشاء بيانات تجريبية أولية للمناطق والمزودين والمنتجات والموصّلين والطلبات"

    def handle(self, *args, **options):
        z1, _ = Zone.objects.get_or_create(
            name="وسط المدينة",
            defaults={
                "delivery_fee": Decimal("5.00"),
                "center_lat": Decimal("36.8065000"),
                "center_lng": Decimal("10.1815000"),
                "is_active": True,
            },
        )
        z2, _ = Zone.objects.get_or_create(
            name="المرسى والضواحي",
            defaults={
                "delivery_fee": Decimal("7.50"),
                "center_lat": Decimal("36.8780000"),
                "center_lng": Decimal("10.3247000"),
                "is_active": True,
            },
        )
        z3, _ = Zone.objects.get_or_create(
            name="أريانة",
            defaults={
                "delivery_fee": Decimal("6.00"),
                "center_lat": Decimal("36.8665000"),
                "center_lng": Decimal("10.1934000"),
                "is_active": True,
            },
        )

        v1, _ = Vendor.objects.get_or_create(
            store_name="مخبزة ومرطبات النخيل",
            defaults={
                "phone": "20111222",
                "zone": z1,
                "latitude": Decimal("36.8080000"),
                "longitude": Decimal("10.1800000"),
                "is_open": True,
            },
        )
        v2, _ = Vendor.objects.get_or_create(
            store_name="سوق الخضار والغلال الطازجة",
            defaults={
                "phone": "22333444",
                "zone": z2,
                "latitude": Decimal("36.8765000"),
                "longitude": Decimal("10.3220000"),
                "is_open": True,
            },
        )

        demo_products = [
            (v1, "صندوق حلويات مشكلة (1 كغ)", "تشكيلة طازجة من الحلويات الشرقية والعصرية", Decimal("28.00"), 15),
            (v1, "خبز تقليدي وفطائر صباحية", "مخبوز صباح اليوم بفرن تقليدي", Decimal("4.50"), 40),
            (v2, "سلة خضار موسمية متكاملة", "طماطم، بطاطس، فلفل، بصل، وأعشاب طازجة", Decimal("16.50"), 25),
            (v2, "صندوق فواكه متنوعة", "تفاح، برتقال، موز، وعنب حسب الموسم", Decimal("22.00"), 18),
        ]
        for vendor, name, desc, price, qty in demo_products:
            Product.objects.get_or_create(
                vendor=vendor,
                name=name,
                defaults={
                    "description": desc,
                    "price": price,
                    "stock_qty": qty,
                    "is_available": True,
                },
            )

        driver, _ = Driver.objects.get_or_create(
            full_name="كريم الموصّل",
            defaults={
                "phone": "55888999",
                "vehicle_type": "moto",
                "is_online": True,
                "current_lat": Decimal("36.8070000"),
                "current_lng": Decimal("10.1820000"),
            },
        )
        driver.selected_zones.add(z1, z3)

        order, created = Order.objects.get_or_create(
            order_code="ORD-1001",
            defaults={
                "client_name": "سارة منصور",
                "client_phone": "98123456",
                "vendor": v1,
                "zone": z1,
                "delivery_lat": Decimal("36.8051000"),
                "delivery_lng": Decimal("10.1842000"),
                "delivery_address": "شارع الحرية، عمارة الأمل، الطابق الثالث",
                "subtotal": Decimal("28.00"),
                "delivery_fee": Decimal("5.00"),
                "total_amount": Decimal("33.00"),
                "status": "ready",
            },
        )
        if created:
            OrderItem.objects.create(
                order=order,
                product=Product.objects.filter(vendor=v1).first(),
                product_name="صندوق حلويات مشكلة (1 كغ)",
                unit_price=Decimal("28.00"),
                quantity=1,
                line_total=Decimal("28.00"),
            )

        self.stdout.write(self.style.SUCCESS("تمت إضافة البيانات التجريبية بنجاح."))
