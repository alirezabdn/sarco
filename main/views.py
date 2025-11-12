from django.shortcuts import render
# from index_page.models import Product
from index_page.models import Product
from django.utils import timezone
from stories.utils import get_active_stories
from .models import HomeSection
# Create your views here.
# def main(request):
#     sale_products = Product.objects.filter(is_sale=True)
#     return render(request, 'Main.html',{'sale_products': sale_products})


def main(request):
    # دریافت محصولات دارای تخفیف
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    stories = get_active_stories()
    return render(request, "main.html", {
        'sale_products': sale_products,
        'stories': stories,
    })

def Amazing_sales(request):
    section = HomeSection.objects.filter(title='liquid_products').first()
    products = section.products.all() if section else []
    return render(request, 'liquid_products.html', {
        'products': products,
        'section_title': 'محصولات مایع'
    })

def best_sellers(request):
    section = HomeSection.objects.filter(title='powder_products').first()
    products = section.products.all() if section else []
    return render(request, 'powder_products.html', {
        'products': products,
        'section_title': 'محصولات پودری'
    })