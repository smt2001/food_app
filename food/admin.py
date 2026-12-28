from django.contrib import admin
from .models import Restaurant, MenuItem, Rider, Order, OrderItem


class MenuItemInline(admin.TabularInline):
    model = MenuItem
    extra = 1


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'rating', 'is_open', 'is_approved')
    list_filter = ('is_open', 'is_approved')
    search_fields = ('name',)
    inlines = [MenuItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price', 'category', 'is_available')
    list_filter = ('category', 'is_available')
    search_fields = ('name',)


@admin.register(Rider)
class RiderAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'vehicle_type', 'is_available', 'is_approved')
    list_filter = ('vehicle_type', 'is_available')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('pk', 'customer_name', 'restaurant', 'status', 'total', 'created_at')
    list_filter = ('status', 'restaurant')
    search_fields = ('customer_name', 'customer_phone')
    inlines = [OrderItemInline]
