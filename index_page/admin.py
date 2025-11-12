from django.contrib import admin
from . import models
from .models import Product, Category, DailyDiscount, UnCategorizedProduct,Order, ProductVariant, DailyDiscountVariant
admin.site.register(models.Customer)
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django import forms
from django.utils import timezone
import jdatetime

# Register your models here.

@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'weight_or_volume', 'price_varient', 'is_sale', 'sale_price_varient')
    list_filter = ('product', 'is_sale')
    search_fields = ('product__name', 'weight_or_volume')


class ProductVariantInline(admin.TabularInline):  # یا admin.StackedInline
    model = ProductVariant
    extra = 1  # تعداد فیلدهای اضافی هنگام افزودن محصول جدید

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductVariantInline]
    list_display = ('name', 'category', 'category_id')
    list_filter = ('category',)  # اضافه کردن فیلتر بر اساس دسته‌بندی
    search_fields = ('name', 'category__name')  # امکان جستجو بر اساس نام محصول و دسته‌بندی

    def get_form(self, request, obj=None, **kwargs):
        """ فیلتر کردن دسته‌بندی‌ها در فرم محصول، فقط دسته‌بندی‌های دارای والد نمایش داده شوند """
        form = super().get_form(request, obj, **kwargs)

        # بررسی اینکه آیا فیلد 'category' در base_fields وجود دارد
        category_field = form.base_fields.get('category')
        if category_field and isinstance(category_field, forms.ModelChoiceField):
            category_field.queryset = Category.objects.filter(parent__isnull=False)

        return form

    def short_description(self, obj):
        """ محدود کردن طول توضیحات برای نمایش در پنل ادمین """
        if obj.description_in_product_page and len(obj.description_in_product_page) > 50:
            return f"{obj.description_in_product_page[:50]}..."
        return obj.description_in_product_page

    short_description.short_description = "Description (Short)"

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'id')
    search_fields = ('name',)

    def get_queryset(self, request):
        """ نمایش فقط دسته‌بندی‌هایی که دارای والد هستند """
        return super().get_queryset(request).exclude(parent=None)

    def get_form(self, request, obj=None, **kwargs):
        """ هنگام ایجاد دسته‌بندی جدید، فقط دسته‌بندی‌های اصلی را به عنوان والد نمایش بده """
        form = super().get_form(request, obj, **kwargs)
        parent_field = form.base_fields.get('parent')

        if isinstance(parent_field, forms.ModelChoiceField):
            parent_field.queryset = Category.objects.filter(parent=None)

        return form

# فیلتر در قسمت سفارشات ثبت شده
class StatusFilter(admin.SimpleListFilter):
    title = 'وضعیت سفارش'  # عنوان فیلتر
    parameter_name = 'status'  # پارامتر URL برای فیلتر

    def lookups(self, request, model_admin):
        # تعریف گزینه‌های فیلتر
        return [
            ('True', 'سفارشات انجام شده'),  # True به معنای سفارشات انجام شده
            ('False', 'سفارشات انجام نشده'),  # False به معنای سفارشات انجام نشده
        ]

    def queryset(self, request, queryset):
        # فیلتر کردن داده‌ها بر اساس انتخاب کاربر
        if self.value() == 'True':
            return queryset.filter(status=True)
        if self.value() == 'False':
            return queryset.filter(status=False)
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('product', 'customer', 'quantity', 'jdate', 'status')
    list_filter = (StatusFilter, 'date')  # استفاده از فیلتر سفارشی
    search_fields = ('customer__name', 'product__name')
    ordering = ('-date',)

    def jdate(self, obj):
        gregorian_date = timezone.localtime(obj.date)
        jalali_date = jdatetime.date.fromgregorian(date=gregorian_date)
        return jalali_date.strftime('%Y/%m/%d')
    jdate.short_description = 'تاریخ'

    class Meta:
        verbose_name = "سفارش ثبت‌شده"
        verbose_name_plural = "سفارشات ثبت‌شده"


class DailyDiscountVariantInline(admin.TabularInline):
    model = DailyDiscountVariant
    extra = 1
    fields = ('weight_or_volume', 'original_price', 'discount_price', 'is_sale')  # اضافه کردن is_sale به فیلدها

@admin.register(DailyDiscount)
class DailyDiscountAdmin(admin.ModelAdmin):
    inlines = [DailyDiscountVariantInline]
    list_display = ('title', 'original_price', 'discount_price', 'is_sale', 'end_time', 'is_active')
    list_editable = ('is_sale',)  # امکان ویرایش مستقیم از لیست
    list_filter = ('is_sale', 'end_time')  # اضافه کردن is_sale به فیلترها
    search_fields = ('title', 'product__name')
    ordering = ('-end_time',)
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'product_description', 'product', 'is_sale')
        }),
        ('تصاویر', {
            'fields': ('image', 'image_2', 'image_3', 'image_4',
                      'img_product_page1', 'img_product_page2'),
        }),
        ('قیمت‌گذاری', {
            'fields': ('original_price', 'discount_price'),
        }),
        ('زمان‌بندی', {
            'fields': ('end_time',),
        }),
    )

    def save_model(self, request, obj, form, change):
        """اگر is_sale غیرفعال باشد، قیمت تخفیفی را برابر قیمت اصلی قرار می‌دهیم"""
        if not obj.is_sale:
            obj.discount_price = obj.original_price
        super().save_model(request, obj, form, change)

# mahsolat bedone dastebandi
class UnCategorizedProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'assign_category_link')
    actions = ['assign_category']

    def get_queryset(self, request):
        """ فقط محصولاتی که دسته‌بندی ندارند را نمایش بده """
        return super().get_queryset(request).filter(category__isnull=True)

    def assign_category_link(self, obj):
        """ نمایش دکمه‌ای که کاربر را به صفحه ویرایش محصول می‌برد تا دسته‌بندی انتخاب کند """
        url = reverse("admin:index_page_product_change", args=[obj.id])
        return format_html(f'<a href="{url}" style="color: blue;">انتخاب دسته‌بندی</a>')

    assign_category_link.short_description = "انتقال به دسته‌بندی"

    @admin.action(description="انتخاب دسته‌بندی برای محصولات انتخاب‌شده")
    def assign_category(self, request, queryset):
        """ اکشنی برای تنظیم دسته‌بندی به‌صورت گروهی """
        category = Category.objects.first()  # یک دسته‌بندی پیش‌فرض انتخاب کنید
        queryset.update(category=category)
        self.message_user(request, f"{queryset.count()} محصول به دسته‌بندی '{category}' انتقال یافت.")

# ثبت UnCategorizedProduct در پنل ادمین به‌جای Product
admin.site.register(UnCategorizedProduct, UnCategorizedProductAdmin)