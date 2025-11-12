from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories',
        verbose_name="دسته‌بندی والد"
    )

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} -> {self.name}"
        return self.name

    # class Meta:
    #     verbose_name = "دسته‌بندی"
    #     verbose_name_plural = "دسته‌بندی‌ها"


    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ['name']

    def __str__(self):
        if self.parent:
            return f"{self.parent} -> {self.name}"
        return self.name


class MyCustomerManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class Customer(AbstractBaseUser):
    email = models.EmailField(max_length=255, unique=True)
    national_code = models.CharField(max_length=10, blank=False)
    zip_code = models.CharField(max_length=10, blank=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = MyCustomerManager()

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser


class Product(models.Model):
    name = models.CharField(max_length=40)
    description = models.CharField(max_length=40, default='', blank=True, null=True)
    description_in_product_page = models.TextField(null=True, blank=True)
    price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="دسته‌بندی"
    )
    # namayesh picture haye mahsol dar safhe mahsolat
    picture = models.ImageField(upload_to='upload/product/')
    picture_2 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    picture_3 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    picture_4 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    # tozihate product page
    image_product_page1 = models.ImageField(upload_to='upload/products_details/', null=False,
                                            blank=False)  # تصویر اول (اجباری)
    description_product_page1 = models.TextField(null=True, blank=True)  # توضیحات اول (اجباری)

    image_product_page2 = models.ImageField(upload_to='upload/products_details/', null=True,
                                            blank=True)  # تصویر دوم (اختیاری)
    description_product_page2 = models.TextField(null=True, blank=True)  # توضیحات دوم (اختیاری)

    # forosh vighe
    is_sale = models.BooleanField(default=False)
    sale_price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    # stars
    star = models.IntegerField(default=0, validators=[MaxValueValidator(5), MinValueValidator(0)])


    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def __str__(self):
        return self.name


# این قسمت برای انواع وزن‌ها و حجم‌های هر محصول هستش
class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    weight_or_volume = models.CharField(max_length=20)  # مثال: "1kg", "15kg", "1L", "5L", "20L"
    price_varient = models.DecimalField(default=0, decimal_places=0, max_digits=12)  # قیمت مختص به هر Variant
    is_sale = models.BooleanField(default=False)  # اضافه کردن فیلد تخفیف
    sale_price_varient = models.DecimalField(default=0, decimal_places=0, max_digits=12)  # قیمت تخفیفی

    class Meta:
        unique_together = ('product', 'weight_or_volume')  # جلوگیری از وزن‌های تکراری برای یک محصول

    def __str__(self):
        return f"{self.product.name} - {self.weight_or_volume}"


# سفارش‌های ثبت‌ شده در سیستم
class Order(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    address = models.CharField(default='', blank=False, max_length=400)
    phone = models.CharField(blank=False, max_length=20)
    date = models.DateField(default=timezone.now)
    status = models.BooleanField(default=False)
    payment = models.ForeignKey('Payment', on_delete=models.SET_NULL, blank=True, null=True)

    class Meta:
        verbose_name = "سفارش ثبت‌شده"
        verbose_name_plural = "سفارشات ثبت‌شده"

    def __str__(self):
        return f"{self.product} - {self.customer}"


class Payment(models.Model):
    user = models.ForeignKey(Customer, on_delete=models.CASCADE)
    payment_number = models.CharField(max_length=100)
    payment_method = models.CharField(max_length=100)
    amount_paid = models.CharField(max_length=100)
    status = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.payment_number


from django.db import models


class DailyDiscount(models.Model):
    title = models.CharField(max_length=255, verbose_name="Name")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    product_description = models.TextField(blank=True, null=True, verbose_name="توضیحات صفحه محصول")
    image = models.ImageField(upload_to='products/', verbose_name="Image")
    image_2 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='upload/product/', blank=True, null=True)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Original Price")
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Discount Price")
    end_time = models.DateTimeField(verbose_name="Offer End Time")
    img_product_page1 = models.ImageField(upload_to='upload/product/', null=True, blank=True)
    img_product_page2 = models.ImageField(upload_to='upload/product/', null=True, blank=True)
    product = models.ForeignKey(
        'Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="محصول مرتبط"
    )
    # اضافه کردن فیلد is_sale
    is_sale = models.BooleanField(default=False, verbose_name="فعال بودن تخفیف")

    def is_active(self):
        """Check if the discount is still active."""
        return self.end_time > timezone.now()

    def get_final_price(self):
        """محاسبه قیمت نهایی با توجه به وضعیت تخفیف"""
        return self.discount_price if self.is_sale else self.original_price

    def get_absolute_url(self):
        return reverse("discount_detail", args=[self.id])

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "تخفیفات روزانه"
        verbose_name_plural = "تخفیفات روزانه"


class DailyDiscountVariant(models.Model):
    daily_discount = models.ForeignKey(
        DailyDiscount,
        on_delete=models.CASCADE,
        related_name='variants'
    )
    weight_or_volume = models.CharField(max_length=20)
    original_price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    discount_price = models.DecimalField(default=0, decimal_places=0, max_digits=12)
    # اضافه کردن فیلد is_sale برای variants
    is_sale = models.BooleanField(default=False, verbose_name="فعال بودن تخفیف")

    class Meta:
        unique_together = ('daily_discount', 'weight_or_volume')

    def get_final_price(self):
        """محاسبه قیمت نهایی برای variant"""
        return self.discount_price if self.is_sale else self.original_price

    def __str__(self):
        return f"{self.daily_discount.title} - {self.weight_or_volume}"

# mahsolat bedone dastebandi
class UnCategorizedProduct(Product):
    class Meta:
        proxy = True
        verbose_name = "محصول بدون دسته‌بندی"
        verbose_name_plural = "محصولات بدون دسته‌بندی"
