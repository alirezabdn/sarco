# stories/models.py
from django.db import models

class Story(models.Model):
    title = models.CharField(max_length=255)
    thumbnail = models.ImageField(upload_to='story_thumbnails/')
    media = models.FileField(upload_to='story_media/')  # می‌تونه ویدیو یا عکس باشه
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def is_video(self):
        return self.media.url.lower().endswith(('.mp4', '.webm', '.avi'))

    def __str__(self):
        return self.title
