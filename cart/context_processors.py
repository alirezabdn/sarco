from .cart import Cart

def cart(request):
    cart = Cart(request)
    return {
        'cart': Cart(request),
        'cart_total_quantity': cart.get_total_quantity(),  # اگر می‌خواهید گزینه دیگری هم داشته باشید
    }