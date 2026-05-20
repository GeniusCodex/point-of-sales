from django.urls import path
from posapp import views

app_name = "posapp"

urlpatterns = [
    path("cashier/", views.cashier_dashboard, name="cashier_dashboard"),
    path("manager/", views.manager_dashboard, name="manager_dashboard"),
    path("admin/", views.admin_dashboard, name="admin_dashboard"),
    path("add_product/", views.add_product, name="add_product"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/<str:method>/", views.checkout, name="checkout"),
    path("receipt/<str:sale_id>/", views.receipt, name="receipt"),
    path("users_roles/", views.users_roles, name="users_roles"),
    path("add_users/", views.add_users, name="add_users"),
    path("stock/", views.stock, name="stock"),
    path("add_stock/<int:product_id>/", views.add_stock, name="add_stock"),
    path("save_stock/", views.save_stock, name="save_stock"),
    path("view_inventory/", views.view_inventory, name="view_inventory"),
    path("product_management/", views.product_management, name="product_management"),
    path("update_product/<int:p_id>/", views.update_product, name="update_product"),
    path("delete_product/<int:p_id>/", views.delete_product, name="delete_product"),
    path("view_orders/", views.view_orders, name="view_orders"),
    path("view_reports/", views.view_reports, name="view_reports"),
    path("branches/", views.branches, name="branches"),
    path("low-stock/", views.low_stock_dashboard, name="low_stock"),
    path("category/", views.category, name="category"),
    path("add_category/", views.add_category, name="add_category")

      
]