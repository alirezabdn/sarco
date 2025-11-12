from django.shortcuts import render
from index_page.models import Product
from .forms import MessageForm
from index_page.models import Product
from .models import Message
# Create your views here.

def contact_us(request):
    # گرفتن محصولات تخفیف‌دار
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()

    # مدیریت فرم پیام‌رسانی
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'index.html')  # صفحه موفقیت (خودت باید بسازی)
    else:
        form = MessageForm()

    # ارسال هر دو داده به قالب
    return render(request, 'contact_us.html', {
        'sale_products': sale_products,
        'form': form
    })

def about_us(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    return render(request, 'About-us.html',{
        'sale_products': sale_products,
    })

def terms_of_service(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    return render(request,'terms_of_service.html',{
        'sale_products': sale_products,
    })

def privacy(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    return render(request,'privacy.html',{
        'sale_products': sale_products,
    })