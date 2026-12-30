from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Restaurant, MenuItem, Rider


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = 'form-control'
            if isinstance(field.widget, forms.Select):
                css = 'form-select'
            elif isinstance(field.widget, forms.CheckboxInput):
                css = 'form-check-input'
            field.widget.attrs.setdefault('class', css)


class RiderRegistrationForm(BootstrapMixin, UserCreationForm):
    username = forms.CharField(
        label='اسم المستخدم', max_length=150,
        help_text='بدون مسافات — مسموح: حروف عربية/إنجليزية، أرقام، والرموز @ . / + - _')
    name = forms.CharField(label='الاسم الكامل', max_length=150)
    phone = forms.CharField(label='رقم الهاتف', max_length=20)
    vehicle_type = forms.ChoiceField(label='نوع المركبة', choices=Rider.VEHICLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']


class RestaurantRegistrationForm(BootstrapMixin, forms.ModelForm):
    username = forms.CharField(label='اسم المستخدم', max_length=150)
    password = forms.CharField(label='كلمة المرور', min_length=8,
                               widget=forms.PasswordInput,
                               help_text='8 أحرف على الأقل')

    class Meta:
        model = Restaurant
        fields = ['name', 'phone', 'address', 'description', 'image']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('اسم المستخدم هذا مستخدم بالفعل، اختر اسم آخر')
        return username


class MenuItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price', 'offer_price', 'category', 'image', 'is_available']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }


class CheckoutForm(BootstrapMixin, forms.Form):
    customer_name = forms.CharField(label='الاسم الكامل', max_length=150)
    customer_phone = forms.CharField(label='رقم الهاتف', max_length=20)
    address = forms.CharField(label='عنوان التوصيل', widget=forms.Textarea(attrs={'rows': 2}))
    payment_method = forms.ChoiceField(label='طريقة الدفع', choices=[
        ('cash', 'نقدي عند الاستلام'),
        ('online', 'دفع إلكتروني (بنك الخرطوم)'),
    ])
    notes = forms.CharField(label='ملاحظات', required=False,
                            widget=forms.Textarea(attrs={'rows': 2}))
