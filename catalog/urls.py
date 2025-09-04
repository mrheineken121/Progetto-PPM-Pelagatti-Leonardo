from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:pk>/', views.update_cart, name='update_cart'),
    path('', views.home_view, name='home'),
    path('<str:sesso>/', views.category_view, name='category'),
    path('<str:sesso>/<str:macro_category>/', views.subcategory_view, name='subcategory'),
    path('<str:sesso>/<str:macro_category>/<str:category>/', views.catalog_view, name='filtered_products'),
    path('<str:sesso>/<str:macro_category>/<str:category>/product/<int:pk>/', views.product_detail, name='product_detail'),
    path('<str:sesso>/<str:macro_category>/<str:category>/product/<int:pk>/simili/', views.similar_products_view, name='similar_products'),
]