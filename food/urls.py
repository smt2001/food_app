from django.urls import path
from django.contrib.auth.views import LoginView
from . import views

app_name = 'food'

urlpatterns = [
    # Customer
    path('', views.home, name='home'),
    path('restaurant/<int:pk>/', views.restaurant_detail, name='restaurant_detail'),
    path('cart/add/<int:item_id>/', views.cart_add, name='cart_add'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/update/<int:item_id>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:pk>/', views.track_order, name='track_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:pk>/status/', views.order_status_api, name='order_status'),
    path('ai/', views.ai_page, name='ai_page'),
    path('ai/ask/', views.ai_ask, name='ai_ask'),

    # Auth
    path('login/', LoginView.as_view(template_name='food/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Rider
    path('rider/register/', views.rider_register, name='rider_register'),
    path('rider/dashboard/', views.rider_dashboard, name='rider_dashboard'),
    path('rider/toggle/', views.rider_toggle, name='rider_toggle'),
    path('rider/counts/', views.rider_counts, name='rider_counts'),
    path('rider/accept/<int:pk>/', views.rider_accept, name='rider_accept'),
    path('rider/deliver/<int:pk>/', views.rider_deliver, name='rider_deliver'),

    # Restaurant owner
    path('owner/register/', views.owner_register, name='owner_register'),
    path('owner/dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner/counts/', views.owner_counts, name='owner_counts'),
    path('owner/order/<int:pk>/status/', views.owner_order_status, name='owner_order_status'),
    path('owner/items/add/', views.owner_item_add, name='owner_item_add'),
    path('owner/items/<int:pk>/edit/', views.owner_item_edit, name='owner_item_edit'),
    path('owner/items/<int:pk>/delete/', views.owner_item_delete, name='owner_item_delete'),
    path('owner/delete/', views.owner_delete_restaurant, name='owner_delete_restaurant'),

    # Site admin
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/restaurant/<int:pk>/delete/', views.admin_delete_restaurant, name='admin_delete_restaurant'),
    path('admin-panel/restaurant/<int:pk>/toggle/', views.admin_toggle_restaurant, name='admin_toggle_restaurant'),
    path('admin-panel/rider/<int:pk>/delete/', views.admin_delete_rider, name='admin_delete_rider'),
    path('admin-panel/rider/<int:pk>/toggle/', views.admin_toggle_rider, name='admin_toggle_rider'),
]
