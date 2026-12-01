from django.urls import path
from . import views

app_name = "delivery_app"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("switch-role/<str:role>/", views.switch_role_view, name="switch_role"),

    # قسم الحريف
    path("client/", views.client_portal_view, name="client_portal"),
    path("api/client/create-order/", views.api_create_order, name="api_create_order"),

    # قسم المزود
    path("vendor/", views.vendor_portal_view, name="vendor_portal"),
    path("api/vendor/add-product/", views.api_vendor_add_product, name="api_vendor_add_product"),
    path("api/vendor/toggle-product/<int:product_id>/", views.api_vendor_toggle_product, name="api_vendor_toggle_product"),
    path("api/vendor/update-price/<int:product_id>/", views.api_vendor_update_price, name="api_vendor_update_price"),
    path("api/vendor/order-status/<int:order_id>/", views.api_vendor_update_order_status, name="api_vendor_update_order_status"),

    # قسم الموصّل (Livreur)
    path("driver/", views.driver_portal_view, name="driver_portal"),
    path("api/driver/update-zones/", views.api_driver_update_zones, name="api_driver_update_zones"),
    path("api/driver/zone-orders/", views.api_driver_zone_orders, name="api_driver_zone_orders"),
    path("api/driver/accept-order/<int:order_id>/", views.api_driver_accept_order, name="api_driver_accept_order"),
    path("api/driver/order-status/<int:order_id>/", views.api_driver_update_order_status, name="api_driver_update_order_status"),
]
