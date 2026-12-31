from django.shortcuts import render, redirect, get_object_or_404
from django.db import IntegrityError
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum, F, Avg

from .models import Restaurant, MenuItem, Rider, Order, OrderItem
from .forms import (RiderRegistrationForm, RestaurantRegistrationForm,
                    MenuItemForm, CheckoutForm)


# ---------- Customer ----------

def home(request):
    restaurants = Restaurant.objects.filter(is_approved=True, is_open=True).prefetch_related('items')
    query = request.GET.get('q', '').strip()
    if query:
        restaurants = restaurants.filter(name__icontains=query)
    stats = {
        'restaurants': restaurants.count(),
        'items': MenuItem.objects.filter(is_available=True, restaurant__in=restaurants).count(),
        'avg': round(restaurants.aggregate(a=Avg('rating'))['a'] or 0, 1),
    }
    return render(request, 'food/home.html', {'restaurants': restaurants, 'query': query, 'stats': stats})


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk, is_approved=True)
    items = restaurant.items.filter(is_available=True)
    return render(request, 'food/restaurant_detail.html', {
        'restaurant': restaurant, 'items': items,
    })


def _cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def cart_add(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id, is_available=True)
    cart = _cart(request)
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    _save_cart(request, cart)
    messages.success(request, f'تمت إضافة {item.name} للسلة')
    return redirect('food:restaurant_detail', pk=item.restaurant_id)


def cart_remove(request, item_id):
    cart = _cart(request)
    cart.pop(str(item_id), None)
    _save_cart(request, cart)
    return redirect('food:cart')


def cart_update(request, item_id):
    cart = _cart(request)
    qty = int(request.POST.get('qty', 1))
    if qty <= 0:
        cart.pop(str(item_id), None)
    else:
        cart[str(item_id)] = qty
    _save_cart(request, cart)
    return redirect('food:cart')


def cart_view(request):
    cart = _cart(request)
    items = []
    total = 0
    for item_id, qty in cart.items():
        try:
            mi = MenuItem.objects.select_related('restaurant').get(pk=int(item_id), is_available=True)
        except (MenuItem.DoesNotExist, ValueError):
            continue
        subtotal = mi.effective_price * qty
        total += subtotal
        items.append({'item': mi, 'qty': qty, 'subtotal': subtotal})
    return render(request, 'food/cart.html', {'cart_items': items, 'total': total})


def checkout(request):
    cart = _cart(request)
    if not cart:
        messages.warning(request, 'سلتك فارغة')
        return redirect('food:home')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            by_restaurant = {}
            for item_id, qty in cart.items():
                try:
                    mi = MenuItem.objects.get(pk=int(item_id), is_available=True)
                except (MenuItem.DoesNotExist, ValueError):
                    continue
                by_restaurant.setdefault(mi.restaurant, []).append((mi, qty))

            orders = []
            for restaurant, entries in by_restaurant.items():
                order = Order.objects.create(
                    customer_name=cd['customer_name'],
                    customer_phone=cd['customer_phone'],
                    address=cd['address'],
                    restaurant=restaurant,
                    payment_method=cd['payment_method'],
                    notes=cd.get('notes', ''),
                )
                for mi, qty in entries:
                    OrderItem.objects.create(
                        order=order, menu_item=mi,
                        quantity=qty, unit_price=mi.effective_price,
                    )
                order.recalc_total()
                orders.append(order)

            my_orders = request.session.get('my_orders', [])
            my_orders += [o.pk for o in orders]
            request.session['my_orders'] = my_orders[-50:]
            _save_cart(request, {})
            return render(request, 'food/order_success.html', {'orders': orders})
    else:
        form = CheckoutForm()
    return render(request, 'food/checkout.html', {'form': form})


def _rider_whatsapp(order):
    if not order.rider or not order.rider.phone_digits:
        return ''
    digits = order.rider.phone_digits
    if digits.startswith('0'):
        digits = '249' + digits[1:]
    elif not digits.startswith('249'):
        digits = '249' + digits
    from urllib.parse import quote
    return f'https://wa.me/{digits}?text=' + quote(f'مرحباً، معك زبون طلب رقم {order.pk}')


def track_order(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('restaurant', 'rider').prefetch_related('items__menu_item'), pk=pk)
    return render(request, 'food/track_order.html', {
        'order': order, 'rider_whatsapp': _rider_whatsapp(order),
        'rider_phone': order.rider.phone_digits if order.rider else '',
    })


def my_orders(request):
    ids = request.session.get('my_orders', [])
    orders = (Order.objects
              .filter(pk__in=ids)
              .select_related('restaurant', 'rider')
              .prefetch_related('items__menu_item'))
    return render(request, 'food/my_orders.html', {'orders': orders})


def order_status_api(request, pk):
    from django.http import JsonResponse
    order = get_object_or_404(Order.objects.select_related('rider'), pk=pk)
    return JsonResponse({
        'status': order.status,
        'status_display': order.get_status_display(),
        'rider_name': order.rider.name if order.rider else '',
        'rider_phone': order.rider.phone_digits if order.rider else '',
        'rider_whatsapp': _rider_whatsapp(order),
        'updated_at': order.updated_at.isoformat(),
    })


# ---------- Auth ----------

def logout_view(request):
    from django.contrib.auth import logout as auth_logout
    auth_logout(request)
    return redirect('food:home')


# ---------- Rider ----------

def rider_register(request):
    if hasattr(request.user, 'rider_profile'):
        return redirect('food:rider_dashboard')
    if request.method == 'POST':
        form = RiderRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
            except IntegrityError:
                form.add_error('username', 'اسم المستخدم هذا مستخدم بالفعل، اختر اسماً آخر')
            else:
                Rider.objects.create(
                    user=user,
                    name=form.cleaned_data['name'],
                    phone=form.cleaned_data['phone'],
                    vehicle_type=form.cleaned_data['vehicle_type'],
                )
                login(request, user)
                messages.success(request, 'تم تسجيلك كسائق توصيل بنجاح!')
                return redirect('food:rider_dashboard')
    else:
        form = RiderRegistrationForm()
    return render(request, 'food/rider_register.html', {'form': form})


@login_required
def rider_dashboard(request):
    rider = get_object_or_404(Rider, user=request.user)
    available = Order.objects.filter(
        status__in=['pending', 'confirmed', 'preparing'], rider__isnull=True
    ).select_related('restaurant').prefetch_related('items__menu_item')
    my_orders = rider.orders.select_related('restaurant').prefetch_related('items__menu_item')
    return render(request, 'food/rider_dashboard.html', {
        'rider': rider,
        'available': available,
        'my_orders': my_orders,
    })


@login_required
def rider_counts(request):
    from django.http import JsonResponse
    rider = get_object_or_404(Rider, user=request.user)
    available = Order.objects.filter(
        status__in=['pending', 'confirmed', 'preparing'], rider__isnull=True).count()
    active = rider.orders.exclude(status__in=['delivered', 'cancelled']).count()
    return JsonResponse({'available': available, 'active': active})


@login_required
def rider_toggle(request):
    rider = get_object_or_404(Rider, user=request.user)
    rider.is_available = not rider.is_available
    rider.save(update_fields=['is_available'])
    return redirect('food:rider_dashboard')


@login_required
def rider_accept(request, pk):
    rider = get_object_or_404(Rider, user=request.user)
    order = get_object_or_404(Order, pk=pk, rider__isnull=True)
    order.rider = rider
    order.status = 'out_for_delivery'
    order.save(update_fields=['rider', 'status', 'updated_at'])
    messages.success(request, f'قبلت الطلب #{order.pk}')
    return redirect('food:rider_dashboard')


@login_required
def rider_deliver(request, pk):
    rider = get_object_or_404(Rider, user=request.user)
    order = get_object_or_404(Order, pk=pk, rider=rider)
    order.status = 'delivered'
    order.save(update_fields=['status', 'updated_at'])
    messages.success(request, f'تم توصيل الطلب #{order.pk}')
    return redirect('food:rider_dashboard')


# ---------- Restaurant Owner ----------

def owner_register(request):
    if hasattr(request.user, 'restaurant'):
        return redirect('food:owner_dashboard')
    if request.method == 'POST':
        form = RestaurantRegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.create_user(username=username, password=password)
            restaurant = form.save(commit=False)
            restaurant.owner = user
            restaurant.save()
            login(request, user)
            messages.success(request, f'تم تسجيل مطعمك {restaurant.name} بنجاح!')
            return redirect('food:owner_dashboard')
    else:
        form = RestaurantRegistrationForm()
    return render(request, 'food/owner_register.html', {'form': form})


@login_required
def owner_dashboard(request):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    orders = restaurant.orders.select_related('rider').prefetch_related('items__menu_item')[:50]
    items = restaurant.items.all()
    stats = {
        'total_orders': restaurant.orders.count(),
        'pending': restaurant.orders.filter(status='pending').count(),
        'delivered': restaurant.orders.filter(status='delivered').count(),
        'revenue': restaurant.orders.filter(status='delivered').aggregate(
            s=Sum(F('total') + F('delivery_fee')))['s'] or 0,
    }
    return render(request, 'food/owner_dashboard.html', {
        'restaurant': restaurant, 'orders': orders, 'items': items, 'stats': stats,
    })


@login_required
def owner_counts(request):
    from django.http import JsonResponse
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    return JsonResponse({
        'total': restaurant.orders.count(),
        'pending': restaurant.orders.filter(status='pending').count(),
        'delivered': restaurant.orders.filter(status='delivered').count(),
        'active': restaurant.orders.exclude(status__in=['delivered', 'cancelled']).count(),
    })


@login_required
def owner_order_status(request, pk):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    order = get_object_or_404(Order, pk=pk, restaurant=restaurant)
    new_status = request.POST.get('status')
    valid = ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled']
    if new_status in valid:
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'تم تحديث حالة الطلب')
    return redirect('food:owner_dashboard')


@login_required
def owner_item_add(request):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.restaurant = restaurant
            item.save()
            messages.success(request, 'تمت إضافة الصنف')
            return redirect('food:owner_dashboard')
    else:
        form = MenuItemForm()
    return render(request, 'food/item_form.html', {'form': form, 'restaurant': restaurant})


@login_required
def owner_item_edit(request, pk):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    item = get_object_or_404(MenuItem, pk=pk, restaurant=restaurant)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'تم تحديث الصنف')
            return redirect('food:owner_dashboard')
    else:
        form = MenuItemForm(instance=item)
    return render(request, 'food/item_form.html', {'form': form, 'restaurant': restaurant, 'item': item})


# ---------- AI Assistant ----------

def ai_page(request):
    from .ai_engine import SUGGESTIONS
    return render(request, 'food/ai.html', {'suggestions': SUGGESTIONS})


def ai_ask(request):
    import json
    from django.http import JsonResponse
    from .ai_engine import ask
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            question = data.get('question', '').strip()
        except Exception:
            question = request.POST.get('question', '').strip()
        if question:
            return JsonResponse(ask(question))
    return JsonResponse({'reply': 'من فضلك اكتب سؤالك', 'cards': [], 'suggestions': []}, status=400)


# ---------- Site Admin (superuser) ----------

from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def admin_panel(request):
    restaurants = Restaurant.objects.all().prefetch_related('items', 'orders')
    riders = Rider.objects.all().prefetch_related('orders')
    return render(request, 'food/admin_panel.html', {
        'restaurants': restaurants, 'riders': riders,
    })


@staff_member_required
def admin_delete_restaurant(request, pk):
    if request.method == 'POST':
        restaurant = get_object_or_404(Restaurant, pk=pk)
        name = restaurant.name
        restaurant.delete()
        messages.success(request, f'تم حذف المطعم "{name}" وجميع طلباته وأصنافه')
    return redirect('food:admin_panel')


@staff_member_required
def admin_toggle_restaurant(request, pk):
    if request.method == 'POST':
        restaurant = get_object_or_404(Restaurant, pk=pk)
        restaurant.is_open = not restaurant.is_open
        restaurant.save(update_fields=['is_open'])
        state = 'مفتوح' if restaurant.is_open else 'مغلق'
        messages.success(request, f'المطعم "{restaurant.name}" أصبح {state}')
    return redirect('food:admin_panel')


@staff_member_required
def admin_toggle_rider(request, pk):
    if request.method == 'POST':
        rider = get_object_or_404(Rider, pk=pk)
        rider.is_available = not rider.is_available
        rider.is_approved = rider.is_available
        rider.save(update_fields=['is_available', 'is_approved'])
        state = 'متاح' if rider.is_available else 'غير متاح'
        messages.success(request, f'السائق "{rider.name}" أصبح {state}')
    return redirect('food:admin_panel')


@staff_member_required
def admin_delete_rider(request, pk):
    if request.method == 'POST':
        rider = get_object_or_404(Rider, pk=pk)
        name = rider.name
        rider.user.delete()
        messages.success(request, f'تم حذف السائق "{name}"')
    return redirect('food:admin_panel')


@login_required
def owner_delete_restaurant(request):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    if request.method == 'POST':
        name = restaurant.name
        restaurant.delete()
        messages.success(request, f'تم حذف المطعم "{name}" نهائياً')
        return redirect('food:home')
    return render(request, 'food/confirm_delete_restaurant.html', {'restaurant': restaurant})


@login_required
def owner_item_delete(request, pk):
    restaurant = get_object_or_404(Restaurant, owner=request.user)
    item = get_object_or_404(MenuItem, pk=pk, restaurant=restaurant)
    item.delete()
    messages.success(request, 'تم حذف الصنف')
    return redirect('food:owner_dashboard')
