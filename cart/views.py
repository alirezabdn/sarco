from django.shortcuts import render, get_object_or_404
from .cart import Cart
from index_page.models import Product, ProductVariant
from django.http import JsonResponse
import re


# Create your views here.
def cart_summary(request):
    cart = Cart(request)
    cart_products = cart.get_prods()
    quantities = cart.get_quants()
    variants = cart.get_variants()  # دریافت نوع محصولات
    total = cart.get_total()
    products_details = cart.get_products_with_details()  # دریافت جزئیات محصولات

    # چک کنید که داده‌ها به درستی دریافت شده‌اند
    print("Total Quantity Test:", cart.get_total_quantity())  # این خط را اضافه کنید
    print("Cart Products:", cart_products)
    print("Quantities:", quantities)
    print("Variants:", variants)
    print("Total:", total)
    print("Products Details:", products_details)

    return render(request, "cart.html", {
        'cart_products': cart_products,
        'quantities': quantities,
        'variants': variants,  # ارسال نوع محصولات به قالب
        'total': total,
        'products_details': products_details  # ارسال جزئیات محصولات به قالب
    })

def cart_add(request):
    cart = Cart(request)
    if request.POST.get('action') == 'post':
        product_id = request.POST.get('product_id')
        product_qty = request.POST.get('product_qty')
        product_variant = request.POST.get('product_type')

        try:
            product_variant = int(product_variant)
            product_qty = int(product_qty)
        except ValueError:
            return JsonResponse({'error': 'مقادیر نامعتبر!'}, status=400)

        if not product_qty or not product_id or not product_variant:
            return JsonResponse({'error': 'تمامی مقادیر باید ارسال شوند!'}, status=400)

        product = get_object_or_404(Product, id=int(product_id))

        # افزودن مقدار تعداد به دیتای سبد خرید
        cart.add(product=product, quantity=product_qty, variant=product_variant)

        cart_quantity = len(cart)
        return JsonResponse({'qty': cart_quantity, 'selected_qty': product_qty})

    return JsonResponse({'error': 'فقط درخواست POST مجاز است!'}, status=405)

def cart_delete(request):
    cart = Cart(request)

    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('product_id'))

        cart.delete(product=product_id)
        response = JsonResponse({'product': product_id})
        return response

def cart_update(request):
    cart = Cart(request)

    if request.POST.get('action') == 'post':
        product_id = int(request.POST.get('product_id'))
        product_qty = int(request.POST.get('product_qty'))

        cart.update(product=product_id, quantity=product_qty)
        response = JsonResponse({'qty': product_qty})
        return response