# stories/views.py
from django.shortcuts import render
from .models import Story

def get_active_stories(request):
    stories = Story.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'stories/carousel.html', {'stories': stories})
