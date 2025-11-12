# admin.py
from django.contrib import admin
from axes.models import AccessAttempt, AccessLog
from .models import UserProfile

@admin.register(AccessAttempt)
class CustomAccessAttemptAdmin(admin.ModelAdmin):
    list_display = ('username', 'ip_address', 'failures_since_start', 'attempt_time')
    search_fields = ('username', 'ip_address')


@admin.register(AccessLog)
class CustomAccessLogAdmin(admin.ModelAdmin):
    list_display = ('username', 'ip_address', 'attempt_time')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'code_meli', 'code_posti', 'email')  # نمایش ایمیل
    search_fields = ('user__username', 'code_meli', 'code_posti', 'email')  # جستجو در ایمیل و فیلدهای دیگر
