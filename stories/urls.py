# stories/urls.py
from django.urls import path
from . import views

app_name = 'stories'

urlpatterns = [
    path('', views.get_active_stories, name='story_list'),
]
