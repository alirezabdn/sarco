# admin.py در اپلیکیشن صفحه اصلی (مثلاً app_main)

from django.contrib import admin
from .models import HomeSection

@admin.register(HomeSection)
class HomeSectionAdmin(admin.ModelAdmin):
    list_display = ('title',)  # نمایش عنوان در لیست
    filter_horizontal = ('products',)  # برای انتخاب راحت‌تر محصولات
