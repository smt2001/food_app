from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Restaurant(models.Model):
    owner = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='restaurant', verbose_name='صاحب المطعم')
    name = models.CharField('اسم المطعم', max_length=150)
    description = models.TextField('الوصف', blank=True)
    image = models.ImageField('صورة المطعم', upload_to='restaurants/', blank=True, null=True)
    phone = models.CharField('رقم الهاتف', max_length=20, blank=True)
    address = models.CharField('العنوان', max_length=200, blank=True)
    is_approved = models.BooleanField('معتمد', default=True)
    is_open = models.BooleanField('مفتوح', default=True)
    rating = models.DecimalField('التقييم', max_digits=3, decimal_places=1, default=4.5)
    created_at = models.DateTimeField('تاريخ الإنشاء', default=timezone.now)

    class Meta:
        verbose_name = 'مطعم'
        verbose_name_plural = 'المطاعم'
        ordering = ['name']

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    CATEGORY_CHOICES = [
        ('meal', 'وجبة'),
        ('drink', 'مشروب'),
        ('dessert', 'حلويات'),
    ]

    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE,
                                   related_name='items', verbose_name='المطعم')
    name = models.CharField('اسم الصنف', max_length=150)
    description = models.TextField('الوصف', blank=True)
    price = models.DecimalField('السعر (ج.س)', max_digits=10, decimal_places=2)
    offer_price = models.DecimalField('سعر العرض (ج.س)', max_digits=10, decimal_places=2,
                                      null=True, blank=True)
    image = models.ImageField('صورة الصنف', upload_to='items/', blank=True, null=True)
    category = models.CharField('التصنيف', max_length=10, choices=CATEGORY_CHOICES, default='meal')
    is_available = models.BooleanField('متوفر', default=True)

    class Meta:
        verbose_name = 'صنف'
        verbose_name_plural = 'الأصناف'
    @property
    def effective_price(self):
        return self.offer_price if self.offer_price else self.price

    @property
    def discount_percent(self):
        if self.offer_price and self.price:
            return int(round((1 - float(self.offer_price) / float(self.price)) * 100))
        return 0

        ordering = ['name']

    def __str__(self):
        return f'{self.name} — {self.restaurant.name}'


class Rider(models.Model):
    VEHICLE_CHOICES = [('motorcycle', 'دراجة نارية'), ('car', 'سيارة'), ('bicycle', 'دراجة')]

    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name='rider_profile', verbose_name='الحساب')
    name = models.CharField('الاسم', max_length=150)
    phone = models.CharField('رقم الهاتف', max_length=20)
    vehicle_type = models.CharField('نوع المركبة', max_length=15,
                                    choices=VEHICLE_CHOICES, default='motorcycle')
    is_approved = models.BooleanField('معتمد', default=True)
    is_available = models.BooleanField('متاح', default=True)
    created_at = models.DateTimeField('تاريخ التسجيل', default=timezone.now)

    class Meta:
        verbose_name = 'سائق توصيل'
        verbose_name_plural = 'سائقو التوصيل'

    def __str__(self):
        return self.name

    @property
    def phone_digits(self):
        """ASCII digits only — safe for tel:/wa.me links."""
        ar = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
        return ''.join(ch for ch in self.phone.translate(ar) if ch.isdigit())


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'قيد الانتظار'),
        ('confirmed', 'مؤكد'),
        ('preparing', 'جاري التحضير'),
        ('out_for_delivery', 'في الطريق'),
        ('delivered', 'تم التوصيل'),
        ('cancelled', 'ملغي'),
    ]
    PAYMENT_CHOICES = [('cash', 'نقدي عند الاستلام'), ('online', 'دفع إلكتروني')]

    customer_name = models.CharField('اسم الزبون', max_length=150)
    customer_phone = models.CharField('رقم الهاتف', max_length=20)
    address = models.TextField('عنوان التوصيل')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE,
                                   related_name='orders', verbose_name='المطعم')
    rider = models.ForeignKey(Rider, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='orders', verbose_name='سائق التوصيل')
    status = models.CharField('الحالة', max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField('طريقة الدفع', max_length=10,
                                      choices=PAYMENT_CHOICES, default='cash')
    total = models.DecimalField('الإجمالي (ج.س)', max_digits=10, decimal_places=2, default=0)
    delivery_fee = models.DecimalField('رسوم التوصيل (ج.س)', max_digits=8, decimal_places=2, default=500)
    notes = models.TextField('ملاحظات', blank=True)
    created_at = models.DateTimeField('تاريخ الطلب', default=timezone.now)
    updated_at = models.DateTimeField('آخر تحديث', auto_now=True)

    class Meta:
        verbose_name = 'طلب'
        verbose_name_plural = 'الطلبات'
        ordering = ['-created_at']

    def __str__(self):
        return f'طلب #{self.pk} — {self.customer_name}'

    def recalc_total(self):
        self.total = sum(i.quantity * i.unit_price for i in self.items.all())
        self.save(update_fields=['total'])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField('الكمية', default=1)
    unit_price = models.DecimalField('سعر الوحدة', max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'بند طلب'
        verbose_name_plural = 'بنود الطلب'

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f'{self.quantity}× {self.menu_item.name}'
