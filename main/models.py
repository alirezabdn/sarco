# models.py در اپلیکیشن صفحه اصلی (مثلاً app_main)

from django.db import models
from index_page.models import Product  # مسیر صحیح اپلیکیشن محصولات را وارد کن


class HomeSection(models.Model):
    SECTION_CHOICES = [
        ('liquid_products', 'شگفت،انگیزها'),
        ('powder_products', 'پرفروش،ترین ها'),
    ]

    title = models.CharField(
        max_length=100,
        choices=SECTION_CHOICES,
        unique=True,
        verbose_name="عنوان بخش"
    )

    products = models.ManyToManyField(Product, verbose_name="محصولات انتخاب‌شده")

    class Meta:
        verbose_name = "بخش صفحه اصلی"
        verbose_name_plural = "بخش‌های صفحه اصلی"

    def __str__(self):
        # نمایش فارسی در لیست مدل‌ها و منوی ادمین
        return dict(self.SECTION_CHOICES).get(self.title, self.title)
