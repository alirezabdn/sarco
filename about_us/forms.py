from django import forms
from .models import Message
from django_recaptcha.fields import ReCaptchaField
import re

class MessageForm(forms.ModelForm):
    captcha = ReCaptchaField()

    class Meta:
        model = Message
        fields = ['email', 'phone', 'text', 'captcha']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'customFormInput', 'placeholder': 'example@gmail.com'}),
            'phone': forms.TextInput(attrs={'class': 'customFormInput', 'placeholder': '09123456789'}),
            'text': forms.Textarea(attrs={'class': 'customFormTextarea', 'placeholder': 'متن خود را وارد کنید'}),
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        if not email:
            raise forms.ValidationError("پست الکترونیکی اجباری است.")
        valid_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']  # دامنه‌های مجاز
        domain = email.split('@')[-1].lower()
        if domain not in valid_domains:
            raise forms.ValidationError("فقط ایمیل‌های با دامنه‌های مجاز (مثل gmail.com) قبول می‌شوند.")
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.match(r'^0\d{10}$', phone):
            raise forms.ValidationError("شماره تماس باید با 0 شروع شود و 11 رقم باشد.")
        return phone

    def clean_text(self):
        text = self.cleaned_data['text']
        if len(text) > 200:
            raise forms.ValidationError("متن شما نمی‌تواند بیشتر از ۲۰۰ کاراکتر باشد.")
        return text