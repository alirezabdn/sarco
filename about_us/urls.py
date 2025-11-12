from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('contact-us/', views.contact_us, name='contact_us'),
    path('about_us/', views.about_us, name='about_us'),
    path('terms_of_service/', views.terms_of_service, name='terms_of_service'),
    path('privacy/', views.privacy, name='privacy'),
]
