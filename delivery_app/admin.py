from django.contrib import admin
from .models import Zone, Vendor, Product, Driver, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_name", "unit_price", "quantity", "line_total")


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "delivery_fee", "center_lat", "center_lng", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ("store_name", "phone", "zone", "is_open")
    list_filter = ("is_open", "zone")
    search_fields = ("store_name", "phone")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "vendor", "price", "stock_qty", "is_available")
    list_filter = ("is_available", "vendor")
    search_fields = ("name",)


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "vehicle_type", "is_online")
    list_filter = ("is_online", "vehicle_type")
    filter_horizontal = ("selected_zones",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_code", "client_name", "vendor", "zone", "driver", "status", "total_amount", "created_at")
    list_filter = ("status", "zone", "vendor")
    search_fields = ("order_code", "client_name", "client_phone")
    inlines = [OrderItemInline]
