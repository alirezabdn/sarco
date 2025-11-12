from django import template

register = template.Library()

@register.filter
def mul(value, arg):
    """ضرب دو مقدار"""
    return float(value) * float(arg)

@register.filter
def div(value, arg):
    """تقسیم دو مقدار"""
    if float(arg) == 0:
        return 0
    return float(value) / float(arg)

@register.filter
def sub(value, arg):
    """تفریق دو مقدار"""
    return float(value) - float(arg)

@register.filter
def absolute_value(value):
    """محاسبه قدر مطلق"""
    return abs(float(value))  # اینجا دیگر نام تابع با نام فیلتر یکی نیست
