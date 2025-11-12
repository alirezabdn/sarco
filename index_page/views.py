from django.shortcuts import render, get_object_or_404
from index_page.models import Product, Category, DailyDiscount, ProductVariant
from django.contrib import messages
from django.shortcuts import redirect
import random
from datetime import datetime
from django.utils import timezone
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.core.cache import cache
from datetime import timedelta
from django.db.models import Q


# Create your views here.


from django.db.models import Prefetch
from stories.utils import get_active_stories

def index_page(request):
    random_products_10, random_products_11, random_products_12 = cache.get('random_powdery_products', (None, None, None))

    if not random_products_10 or not random_products_11 or not random_products_12:
        # اگر کش وجود نداشت، محصولات تصادفی جدید ایجاد و در کش ذخیره کنید
        random_products_10, random_products_11, random_products_12 = get_random_powdery_products()
        cache.set('random_powdery_products', (random_products_10, random_products_11, random_products_12),
                  timeout=timedelta(hours=24).total_seconds())

    # همه محصولات همراه با Variant ها
    all_products = Product.objects.prefetch_related(
        Prefetch('variants', queryset=ProductVariant.objects.all())
    ).all()

    # تخفیف ها (از is_sale در ProductVariant استفاده می‌شود)
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()

    # تخفیفات روزانه
    discounts = DailyDiscount.objects.filter(end_time__gte=timezone.now())
    # دسته‌بندی‌های والد (مثل پودری و مایع)
    parent_categories = Category.objects.filter(parent=None)
    stories = get_active_stories()
    # ارسال محصولات و دسته‌بندی‌ها به Template
    return render(request, 'index.html', {
        'products': all_products,
        'sale_products': sale_products,
        'parent_categories': parent_categories,
        'discounts': discounts,
        'random_products_10': random_products_10,
        'random_products_11': random_products_11,
        'random_products_12': random_products_12,
        'stories': stories,
    })

from .models import Product, ProductVariant
from django.db.models import Prefetch

def all_products_view(request):
    all_products = Product.objects.prefetch_related(
        Prefetch('variants', queryset=ProductVariant.objects.all())
    ).all()

    return render(request, 'all_products.html', {
        'products': all_products
    })

# تخفیفات روزانه
def discount_detail(request, discount_id):
    discount = get_object_or_404(DailyDiscount, id=discount_id)
    return render(request, "discount_detail.html", {"discount": discount})


def product(request, pk):
    # دریافت محصول خاص بر اساس pk
    product = get_object_or_404(Product, id=pk)

    # انتخاب ۵ محصول تصادفی
    all_products = list(Product.objects.exclude(id=pk))  # محصول فعلی از لیست حذف می‌شود
    random_products = random.sample(all_products, min(len(all_products), 5))
    # دریافت وزن‌های مختلف محصول
    variants = product.variants.all()

    # ارسال محصول و محصولات تصادفی به قالب
    return render(request, 'product_page.html', {
        'product': product,
        'random_products': random_products,
        'variants': variants
    })



def category_view(request, cat):
    cat = cat.replace("-", " ")
    try:
        category = get_object_or_404(Category, name=cat)
        # استفاده از prefetch_related برای بهینه‌سازی کوئری‌ها و دسترسی به واریانت‌ها
        products = Product.objects.filter(category=category).prefetch_related('variants')
        subcategories = category.subcategories.all()  # زیر دسته‌بندی‌های این دسته
        return render(request, 'Multile_product_page.html', {
            'products': products,
            'category': category,
            'subcategories': subcategories,
        })
    except Category.DoesNotExist:
        messages.success(request, ("دسته بندی وجود ندارد"))





# gharar ghereftan mahsolat daron dastebandi ha
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from django.db.models import Prefetch

def category_products(request, category_id):
    # دریافت دسته‌بندی بر اساس id
    category = get_object_or_404(Category, id=category_id)

    # فیلتر کردن محصولات مرتبط با این دسته‌بندی با بارگذاری بهینه variants
    products = Product.objects.filter(category=category).prefetch_related(
        Prefetch('variants', queryset=ProductVariant.objects.all())
    )

    # محصولات تخفیف‌دار بر اساس ProductVariant
    sale_products = Product.objects.filter(
        category=category,
        variants__is_sale=True
    ).prefetch_related(
        Prefetch('variants', queryset=ProductVariant.objects.filter(is_sale=True))
    ).distinct()

    # اعمال صفحه‌بندی
    paginator = Paginator(products, 16)  # نمایش 16 محصول در هر صفحه
    page_number = request.GET.get('page')  # دریافت شماره صفحه از پارامترهای URL
    page_obj = paginator.get_page(page_number)  # دریافت صفحه مربوطه

    return render(request, 'Multile_product_page.html', {
        'category': category,
        'page_obj': page_obj,  # لیست محصولات صفحه‌شده
        'sale_products': sale_products  # محصولات دارای تخفیف
    })


def product_search(request):
    query = request.GET.get('search', '').strip()
    print(f"Query: {query}")  # چاپ مقدار جستجو در کنسول
    products = []
    if query:
        products = Product.objects.filter(name__icontains=query)

    product_data = [{'name': product.name, 'pk': product.pk} for product in products]
    print(f"Found products: {product_data}")  # چاپ نتایج پیدا شده
    return JsonResponse({'products': product_data})


# نمایش محصولات رندوم در هر 24 ساعت در صفحه اصلی
def get_random_powdery_products():
    # دریافت دسته‌بندی‌های با id=10 و id=11
    powdery_category_10 = Category.objects.filter(id=10).first()
    powdery_category_11 = Category.objects.filter(id=11).first()

    # لیست محصولات برای دسته‌بندی ۱۰
    products_10 = []
    if powdery_category_10:
        products_10 = list(Product.objects.filter(category=powdery_category_10))

    # لیست محصولات برای دسته‌بندی ۱۱
    products_11 = []
    if powdery_category_11:
        products_11 = list(Product.objects.filter(category=powdery_category_11))

    # ترکیب محصولات از دسته‌بندی‌های ۱۰ و ۱۱
    combined_products = products_10 + products_11

    # انتخاب ۸ محصول تصادفی از هر دسته‌بندی
    random_products_10 = random.sample(products_10, min(len(products_10), 8))
    random_products_11 = random.sample(products_11, min(len(products_11), 8))
    random_products_12 = random.sample(combined_products, min(len(combined_products), 8))

    return random_products_10, random_products_11, random_products_12

