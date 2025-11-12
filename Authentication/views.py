from django.shortcuts import render
# from .models import Product, Categoty
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from django.core.mail import EmailMessage
from .forms import SignupForm, CustomAuthenticationForm, SetPasswordForm
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.template.loader import render_to_string
from django.contrib.sites.shortcuts import get_current_site
from .tokens import account_activation_token
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .forms import PasswordResetForm
from .decorators import user_not_authenticated
from django.db.models.query_utils import Q
from django.views.decorators.csrf import csrf_protect
from index_page.models import Product
from django.conf import settings


# Create your views here.

def activate(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except:
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()

        messages.success(request, "Thank you for your email confirmation. Now you can login your account.")
        return redirect('login')
    else:
        messages.error(request, "Activation link is invalid!")

    return redirect('Home')


def activateEmail(request, user, to_email):
    mail_subject = "Activate your user account."
    message = render_to_string("template_activate_account.html", {
        'user': user.username,
        'domain': get_current_site(request).domain,
        'uid': urlsafe_base64_encode(force_bytes(user.pk)),
        'token': account_activation_token.make_token(user),
        "protocol": 'https' if request.is_secure() else 'http'
    })
    email = EmailMessage(mail_subject, message, to=[to_email])
    if email.send():
        messages.success(request, f'Dear <b>{user}</b>, please go to you email <b>{to_email}</b> inbox and click on \
                received activation link to confirm and complete the registration. <b>Note:</b> Check your spam folder.')
    else:
        messages.error(request, f'Problem sending email to {to_email}, check if you typed it correctly.')


# Authentication/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .forms import SignupForm
from axes.decorators import axes_dispatch
from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import SignupForm

def signup_user(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()  # فرم خودش هم User و هم UserProfile را ذخیره می‌کند
            user.is_active = False  # فعال‌سازی دستی بعداً انجام شود
            user.save()
            return redirect('login')  # به‌دلخواه می‌توان صفحه تأیید ایمیل یا پیام موفقیت گذاشت
    else:
        form = SignupForm()

    return render(request, 'signup.html', {'form': form,
                                           "sale_products": sale_products,})



@csrf_protect
def custom_login(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    if request.user.is_authenticated:
        return redirect("Home")

    if request.method == "POST":
        form = CustomAuthenticationForm(request=request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"سلام {user.username} به سارکو خوش آمدید")
                return redirect("Home")
            else:
                messages.error(request, "نام کاربری یا پسورد اشتباه است، لطفاً دوباره تلاش کنید.")
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = CustomAuthenticationForm()

    # ارسال RECAPTCHA_PUBLIC_KEY به قالب
    return render(
        request=request,
        template_name="login.html",
        context={
            "form": form,
            "sale_products": sale_products,
            "recaptcha_public_key": settings.RECAPTCHA_PUBLIC_KEY  # اضافه کردن کلید عمومی
        }
    )


@login_required
def custom_logout(request):
    logout(request)
    messages.info(request, "به امید دیدار مجدد")
    return redirect("Home")


@login_required
def password_change(request):
    user = request.user

    if request.method == 'POST':
        form = SetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "پسورد شما تغییر کرد")
            return redirect('login')
        else:
            for error in list(form.errors.values()):
                messages.error(request, error)

    form = SetPasswordForm(user)

    # دریافت محصولات دارای تخفیف
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()

    return render(request, 'reset_password_confirm.html', {
        'form': form,
        'sale_products': sale_products
    })


@user_not_authenticated
def password_reset_request(request):
    sale_products = Product.objects.filter(variants__is_sale=True).distinct()
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user_email = form.cleaned_data['email']
            associated_user = get_user_model().objects.filter(Q(email=user_email)).first()
            if associated_user:
                subject = "Password Reset request"
                message = render_to_string("template_reset_password.html", {
                    'user': associated_user,
                    'domain': get_current_site(request).domain,
                    'uid': urlsafe_base64_encode(force_bytes(associated_user.pk)),
                    'token': account_activation_token.make_token(associated_user),
                    "protocol": 'https' if request.is_secure() else 'http'
                })
                email = EmailMessage(subject, message, to=[associated_user.email])
                if email.send():
                    messages.success(request,
                                     """
                            لطفاً ایمیل خود را بررسی کنید و بر 
                            روی لینک فعال‌سازی که به شما
                             ارسال شده است کلیک کنید تا فرآیند تغییر رمز عبور تکمیل شود
                        """
                                     )
                else:
                    messages.error(request, "Problem sending reset password email, <b>SERVER PROBLEM</b>")

            return redirect('Home')

        for key, error in list(form.errors.items()):
            if key == 'captcha' and error[0] == 'This field is required.':
                messages.error(request, "را کامل کنید reCAPTCHA لطفا")
                continue

    form = PasswordResetForm()
    return render(
        request=request,
        template_name="reset_password(email_address).html",
        context={"form": form, 'sale_products': sale_products}
    )


def passwordResetConfirm(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except:
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request,
                                 "رمز عبور شما با موفقیت تغییر یافت. شما اکنون می‌توانید با رمز عبور جدید خود وارد حساب کاربری‌تان شوید")
                return redirect('Home')
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)

        form = SetPasswordForm(user)
        return render(request, 'reset_password_confirm.html', {'form': form})
    else:
        messages.error(request, "Link is expired")

    messages.error(request, 'مشکلی پیش آمد . به صفحه اصلی هدایت شدید')
    return redirect("Home")
