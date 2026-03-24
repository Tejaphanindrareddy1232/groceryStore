from django.urls import path
from . import views

urlpatterns = [
    path('', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('products/', views.products_page, name='products'),
    path('cart/', views.cart_view, name='cart'),
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),

    path('checkout/', views.checkout, name='checkout'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]