
from .models import Story

def get_active_stories():
    return Story.objects.filter(is_active=True).order_by('-created_at')
