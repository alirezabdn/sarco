from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, SetPasswordForm
from django import forms
from django.contrib.auth import get_user_model
from django_recaptcha.fields import ReCaptchaField
from django_recaptcha.widgets import ReCaptchaV2Checkbox
from django.contrib.auth.forms import UserCreationForm, SetPasswordForm, PasswordResetForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

# Authentication/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import re
from .models import UserProfile


class SignupForm(UserCreationForm):
    code_meli = forms.CharField(
        max_length=10,
        required=True,
        label='کد ملی',
        widget=forms.TextInput(attrs={'placeholder': 'کد ملی ', 'class': 'form__input'})
    )
    code_posti = forms.CharField(
        max_length=10,
        required=True,
        label='کد پستی',
        widget=forms.TextInput(attrs={'placeholder': 'کد پستی ', 'class': 'form__input'})
    )
    email = forms.EmailField(
        required=True,
        label='ایمیل',
        widget=forms.EmailInput(attrs={'placeholder': 'ایمیل  ', 'class': 'form__input'})
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        label='نام کاربری',
        widget=forms.TextInput(attrs={'placeholder': 'نام کاربری ', 'class': 'form__input'}),
        error_messages={
            'required': 'لطفاً نام کاربری خود را وارد کنید.'
        }
    )
    password1 = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput(attrs={'placeholder': 'رمز عبور ', 'class': 'form__input'}),
        error_messages={
            'required': 'لطفاً رمز عبور را وارد کنید.'
        }
    )
    password2 = forms.CharField(
        label='تکرار رمز عبور',
        widget=forms.PasswordInput(attrs={'placeholder': 'رمز عبور ', 'class': 'form__input'}),
        error_messages={
            'required': 'لطفاً تکرار رمز عبور را وارد کنید.'
        }
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'code_meli', 'code_posti', 'password1', 'password2')

    def clean_code_meli(self):
        code = self.cleaned_data['code_meli']
        if not re.match(r'^\d{10}$', code):
            raise forms.ValidationError('کد ملی باید 10 رقمی و فقط شامل ارقام باشد.')
        return code

    def clean_code_posti(self):
        code = self.cleaned_data['code_posti']
        if not re.match(r'^\d{10}$', code):
            raise forms.ValidationError('کد پستی باید 10 رقمی و فقط شامل ارقام باشد.')
        return code

    def clean_email(self):
        email = self.cleaned_data['email']
        if UserProfile.objects.filter(email=email).exists():
            raise forms.ValidationError('این ایمیل قبلاً ثبت شده است.')
        return email

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('رمزهای عبور وارد شده مطابقت ندارند.')
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                code_meli=self.cleaned_data['code_meli'],
                code_posti=self.cleaned_data['code_posti'],
                email=self.cleaned_data['email']
            )
        return user


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(help_text='A valid email address, please.', required=True)

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super(UserRegistrationForm, self).save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()

        return user


from django import forms
from django.contrib.auth.forms import SetPasswordForm as DjangoSetPasswordForm
from django.utils.translation import gettext_lazy as _


class SetPasswordForm(DjangoSetPasswordForm):
    error_messages = {
        'password_mismatch': _("پسوردها مطابقت ندارند."),
    }

    class Meta:
        model = get_user_model()
        fields = ['new_password1', 'new_password2']


class PasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super(PasswordResetForm, self).__init__(*args, **kwargs)

    captcha = ReCaptchaField()


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label='',
        widget=forms.TextInput(attrs={'placeholder': 'لطفا نام کاربری خود را وارد کنید', 'class': 'form__input'}),
        error_messages={
            'required': 'لطفاً نام کاربری خود را وارد کنید.'
        }
    )
    password = forms.CharField(
        label='',
        widget=forms.PasswordInput(attrs={'placeholder': 'پسورد خود را وارد کنید', 'class': 'form__input'}),
        error_messages={
            'required': 'لطفاً پسورد خود را وارد کنید.'
        }
    )
    captcha = ReCaptchaField(
        widget=ReCaptchaV2Checkbox,
        error_messages={
            'required': 'را کامل کنید reCAPTCHA لطفا',
            'invalid': 'reCAPTCHA نامعتبر است. لطفاً دوباره تلاش کنید.'
        }
    )

    def confirm_login_allowed(self, user):
        if not user.is_active:
            raise forms.ValidationError(
                "این حساب کاربری غیرفعال است.",
                code='inactive',
            )

    def get_invalid_login_error(self):
        return forms.ValidationError(
            'نام کاربری یا پسورد اشتباه است. لطفاً دوباره تلاش کنید.',
            code='invalid_login',
            params={'username': self.username_field.verbose_name},
        )
