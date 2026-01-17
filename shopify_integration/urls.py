"""
URL configuration for shopify_integration app.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),
    
    # Product URLs - Real-time from Shopify
    path('products/', views.product_list, name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    
    # Customer URLs - Real-time from Shopify
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    
    # Order URLs - Real-time from Shopify
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    
    # Merchant URLs
    path('merchant/', views.merchant_dashboard, name='merchant_dashboard'),
    path('merchant/login/', views.merchant_login, name='merchant_login'),
    path('merchant/signup/', views.merchant_signup, name='merchant_signup'),
    path('merchant/logout/', views.merchant_logout, name='merchant_logout'),
    path('merchant/add-product/', views.merchant_add_product, name='merchant_add_product'),
]
