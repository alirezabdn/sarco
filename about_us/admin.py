from django.contrib import admin
from .models import Message

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('email', 'phone', 'text', 'created_at')  # ستون‌هایی که می‌خوای نشون داده بشن
    list_filter = ('created_at',)  # فیلتر بر اساس تاریخ
    search_fields = ('email', 'phone', 'text')  # امکان جستجو