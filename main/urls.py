from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name="main"),
    path('شگفت،انگیزها/', views.Amazing_sales, name='Amazing sales'),
    path('پرفروش،ترین ها/', views.best_sellers, name='best sellers'),
]
