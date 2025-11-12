from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index_page, name="Home"),
    path("product/<int:pk>", views.product, name="product"),
    path("category/<str:cat>", views.Category, name="category"),
    path('category/<int:category_id>/products/', views.category_products, name='category_products'),# دسته‌بندی با شناسه
    path('search/', views.product_search, name='product_search'),
    path("discount/<int:discount_id>/", views.discount_detail, name="discount_detail"),
    path('all-products/', views.all_products_view, name='all_products'),
]
