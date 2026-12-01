from decimal import Decimal
from django.db import models
from django.utils import timezone


class Zone(models.Model):
    name = models.CharField("اسم المنطقة", max_length=120, unique=True)
    delivery_fee = models.DecimalField("رسوم التوصيل", max_digits=10, decimal_places=2, default=Decimal("5.00"))
    center_lat = models.DecimalField("خط العرض للمنطقة", max_digits=10, decimal_places=7, default=Decimal("36.8065000"))
    center_lng = models.DecimalField("خط الطول للمنطقة", max_digits=10, decimal_places=7, default=Decimal("10.1815000"))
    is_active = models.BooleanField("نشطة", default=True)

    class Meta:
        verbose_name = "منطقة عمل"
        verbose_name_plural = "مناطق العمل"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.delivery_fee})"


class Vendor(models.Model):
    store_name = models.CharField("اسم المزود / المتجر", max_length=150)
    phone = models.CharField("رقم الهاتف", max_length=30, blank=True)
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="vendors")
    latitude = models.DecimalField("خط العرض", max_digits=10, decimal_places=7, default=Decimal("36.8065000"))
    longitude = models.DecimalField("خط الطول", max_digits=10, decimal_places=7, default=Decimal("10.1815000"))
    is_open = models.BooleanField("مفتوح للطلبات", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "مزود"
        verbose_name_plural = "المزودون"
        ordering = ["-created_at"]

    def __str__(self):
        return self.store_name


class Product(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="products")
    name = models.CharField("اسم المنتج / السلعة", max_length=160)
    description = models.TextField("وصف مختصر", blank=True)
    price = models.DecimalField("السعر", max_digits=10, decimal_places=2)
    stock_qty = models.PositiveIntegerField("الكمية المتوفرة", default=20)
    is_available = models.BooleanField("متاح للعرض", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "منتج"
        verbose_name_plural = "المنتجات"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.price}"


class Driver(models.Model):
    full_name = models.CharField("اسم الموصّل", max_length=150)
    phone = models.CharField("رقم الهاتف", max_length=30, blank=True)
    vehicle_type = models.CharField(
        "نوع الوسيلة",
        max_length=20,
        choices=[("moto", "دراجة نارية"), ("car", "سيارة"), ("bike", "دراجة هوائية")],
        default="moto",
    )
    is_online = models.BooleanField("متاح للعمل", default=True)
    selected_zones = models.ManyToManyField(Zone, blank=True, related_name="drivers", verbose_name="مناطق العمل")
    current_lat = models.DecimalField("خط العرض الحالي", max_digits=10, decimal_places=7, null=True, blank=True)
    current_lng = models.DecimalField("خط الطول الحالي", max_digits=10, decimal_places=7, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "موصّل (Livreur)"
        verbose_name_plural = "الموصّلون (Livreurs)"
        ordering = ["id"]

    def __str__(self):
        return self.full_name


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "بانتظار قبول المزود"),
        ("accepted", "مقبول من المزود"),
        ("preparing", "قيد التجهيز"),
        ("ready", "جاهز للتوصيل"),
        ("picked_up", "استلمه الموصّل وفي الطريق"),
        ("delivered", "تم التوصيل"),
        ("cancelled", "ملغى"),
    ]

    order_code = models.CharField("رمز الطلب", max_length=30, unique=True)
    client_name = models.CharField("اسم الحريف", max_length=150)
    client_phone = models.CharField("هاتف الحريف", max_length=40)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name="orders")
    zone = models.ForeignKey(Zone, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")

    # إحداثيات GPS للحريف
    delivery_lat = models.DecimalField("خط العرض (Latitude)", max_digits=10, decimal_places=7)
    delivery_lng = models.DecimalField("خط الطول (Longitude)", max_digits=10, decimal_places=7)
    delivery_address = models.CharField("تفاصيل العنوان / ملاحظة المكان", max_length=255, blank=True)

    subtotal = models.DecimalField("مجموع السلع", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    delivery_fee = models.DecimalField("رسوم التوصيل", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField("المجموع الكلي", max_digits=10, decimal_places=2, default=Decimal("0.00"))

    status = models.CharField("حالة الطلب", max_length=25, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "طلب"
        verbose_name_plural = "الطلبات"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order_code} - {self.client_name}"

    def google_maps_url(self):
        return f"https://www.google.com/maps?q={self.delivery_lat},{self.delivery_lng}"

    def mark_delivered(self):
        self.status = "delivered"
        self.delivered_at = timezone.now()
        self.save()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField("اسم السلعة وقت الطلب", max_length=160)
    unit_price = models.DecimalField("سعر الوحدة وقت الطلب", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField("الكمية", default=1)
    line_total = models.DecimalField("إجمالي السطر", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "عنصر طلب"
        verbose_name_plural = "عناصر الطلبات"

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
