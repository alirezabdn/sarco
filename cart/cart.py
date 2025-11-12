from index_page.models import Product, ProductVariant


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('session_key')
        if 'session_key' not in request.session:
            cart = self.session['session_key'] = {}
        self.cart = cart

    def add(self, product, quantity, variant):
        product_id = str(product.id)
        product_qty = int(quantity)
        product_variant = str(variant)

        if product_id in self.cart:
            self.cart[product_id]['quantity'] += product_qty
        else:
            self.cart[product_id] = {
                'quantity': product_qty,
                'variant': product_variant,
                'selected_qty': product_qty  # ذخیره مقدار انتخاب شده
            }
        self.session.modified = True

    def __len__(self):
        """
        تعداد کل آیتم‌های موجود در سبد خرید
        """
        return len(self.cart)

    def get_prods(self):
        """
        دریافت لیست محصولات موجود در سبد خرید
        """
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        return products

    def get_quants(self):
        """
        دریافت تعداد هر محصول در سبد خرید
        """
        quantities = {product_id: item['quantity'] for product_id, item in self.cart.items()}
        return quantities

    def get_variants(self):
        """
        دریافت نوع (variant) هر محصول در سبد خرید
        """
        variants = {product_id: item['variant'] for product_id, item in self.cart.items()}
        return variants

    def delete(self, product):
        """
        حذف یک محصول از سبد خرید
        """
        product_id = str(product)

        if product_id in self.cart:
            del self.cart[product_id]

        self.session.modified = True

    def update(self, product, quantity):
        """
        به‌روزرسانی تعداد یک محصول در سبد خرید
        """
        product_id = str(product)
        product_qty = int(quantity)

        if product_id in self.cart:
            self.cart[product_id]['quantity'] = product_qty

        self.session.modified = True

    def get_total(self):
        """
        محاسبه کل مبلغ سبد خرید با توجه به نوع محصول و تعداد
        """
        total = 0
        for key, item in self.cart.items():
            product_id = int(key)
            variant_id = int(item['variant'])

            try:
                product = Product.objects.get(id=product_id)
                variant = ProductVariant.objects.get(id=variant_id, product=product)
                # استفاده از قیمت تخفیف‌دار اگر وجود داشته باشد
                price_to_use = variant.sale_price_varient if variant.sale_price_varient > 0 else variant.price_varient
                total += price_to_use * item['quantity']
            except (Product.DoesNotExist, ProductVariant.DoesNotExist):
                continue

        return total

    def get_products_with_details(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)

        products_details = []
        for key, item in self.cart.items():
            key = int(key)
            for product in products:
                if product.id == key:
                    variant = ProductVariant.objects.filter(product=product, id=item['variant']).first()
                    if variant:
                        # بررسی وجود قیمت تخفیف‌دار
                        display_price = variant.sale_price_varient if variant.sale_price_varient > 0 else variant.price_varient
                        product_detail = {
                            'product': product,
                            'quantity': item['quantity'],
                            'selected_qty': item.get('selected_qty', item['quantity']),
                            'price': display_price,  # قیمت نمایشی (تخفیف‌دار یا اصلی)
                            'original_price': variant.price_varient,  # قیمت اصلی برای نمایش خط‌خورده (در صورت نیاز)
                            'sale_price': variant.sale_price_varient,  # قیمت تخفیف‌دار
                            'variant': variant,
                            'total_price': display_price * item['quantity']  # مجموع قیمت بر اساس قیمت نمایشی
                        }
                        products_details.append(product_detail)
        return products_details

    def get_total_quantity(self):
        """
        تعداد کل آیتم‌ها با احتساب quantity هر محصول
        """
        return sum(item['quantity'] for item in self.cart.values())
