"""Smart assistant engine — analyzes real order data to answer customer questions."""
import re
from django.db.models import Sum, Count, Q
from .models import Restaurant, MenuItem, OrderItem, Order


def normalize(text):
    text = text.strip().lower()
    text = re.sub(r'[ً-ْٰ]', '', text)          # tashkeel
    text = text.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    text = text.replace('ى', 'ي').replace('ة', 'ه')
    return text


def _item_card(mi, extra=''):
    return {
        'type': 'item',
        'name': mi.name,
        'restaurant': mi.restaurant.name,
        'restaurant_id': mi.restaurant_id,
        'price': float(mi.effective_price),
        'old_price': float(mi.price) if mi.offer_price else None,
        'image': mi.image.url if mi.image else '',
        'extra': extra,
    }


def _restaurant_card(r, extra=''):
    return {
        'type': 'restaurant',
        'name': r.name,
        'rating': float(r.rating),
        'image': r.image.url if r.image else '',
        'address': r.address,
        'restaurant_id': r.pk,
        'extra': extra,
    }


def top_ordered_items(limit=5):
    rows = (OrderItem.objects
            .values('menu_item_id', 'menu_item__name', 'menu_item__restaurant__name')
            .annotate(qty=Sum('quantity'))
            .order_by('-qty')[:limit])
    cards = []
    for row in rows:
        try:
            mi = MenuItem.objects.select_related('restaurant').get(pk=row['menu_item_id'])
            cards.append(_item_card(mi, f"اتطلب {row['qty']} مرة"))
        except MenuItem.DoesNotExist:
            pass
    return cards


def top_ordered_restaurants(limit=5):
    return [_restaurant_card(r, f"{r.orders_count} طلب")
            for r in Restaurant.objects.filter(is_open=True, is_approved=True)
            .annotate(orders_count=Count('orders')).order_by('-orders_count')[:limit]]


def fastest_restaurants(limit=5):
    """Average delivery minutes from delivered orders; fallback estimate."""
    stats = {}
    for o in Order.objects.filter(status='delivered').select_related('restaurant'):
        mins = (o.updated_at - o.created_at).total_seconds() / 60
        if 1 <= mins <= 300:
            stats.setdefault(o.restaurant_id, []).append(mins)
    results = []
    for r in Restaurant.objects.filter(is_open=True, is_approved=True):
        times = stats.get(r.pk)
        avg = sum(times) / len(times) if times else 20 + (r.pk % 4) * 5
        results.append((avg, r))
    results.sort(key=lambda x: x[0])
    return [_restaurant_card(r, f"توصيل ~{int(avg)} دقيقة") for avg, r in results[:limit]]


def best_rated(limit=5):
    return [_restaurant_card(r) for r in
            Restaurant.objects.filter(is_open=True, is_approved=True)
            .order_by('-rating')[:limit]]


def offers(limit=6):
    items = (MenuItem.objects
             .filter(offer_price__isnull=False, is_available=True,
                     restaurant__is_open=True, restaurant__is_approved=True)
             .select_related('restaurant'))
    return [_item_card(mi, f"وفّر {mi.discount_percent}%") for mi in items[:limit]]


def cheapest_items(limit=5):
    items = list(MenuItem.objects
                 .filter(is_available=True, restaurant__is_open=True,
                         restaurant__is_approved=True)
                 .select_related('restaurant'))
    items.sort(key=lambda mi: float(mi.effective_price))
    return [_item_card(mi) for mi in items[:limit]]


def by_category(category, limit=6):
    items = (MenuItem.objects
             .filter(category=category, is_available=True,
                     restaurant__is_open=True, restaurant__is_approved=True)
             .select_related('restaurant')[:limit])
    return [_item_card(mi) for mi in items]


SYNONYMS = {
    'برقر': ['برقر', 'برغر', 'برجر', 'burger'],
    'برجر': ['برجر', 'برقر', 'برغر', 'burger'],
    'بيتزا': ['بيتزا', 'piza', 'pizza'],
    'شاورما': ['شاورما', 'shawarma', 'شاورمه'],
    'دجاج': ['دجاج', 'فراخ', 'chicken', 'كرسبي', 'كنج', 'كنك'],
    'فطير': ['فطير', 'فطيرة', 'فطائر', 'manakish', 'مناقيش'],
    'فول': ['فول', 'ful', 'فول مدمس'],
    'كباب': ['كباب', 'kebab', 'كبابه'],
    'ساندويتش': ['ساندويتش', 'سندوتش', 'sandwich', 'سندويش'],
    'سندوتش': ['سندوتش', 'ساندويتش', 'sandwich', 'سندويش'],
    'فراخ': ['فراخ', 'دجاج', 'chicken', 'كرسبي'],
    'برغر': ['برغر', 'برقر', 'برجر', 'burger'],
    'مكرونة': ['مكرونة', 'مكرونه', 'pasta', 'باستا'],
    'شوربة': ['شوربة', 'شوربه', 'soup', 'شية', 'عدس'],
    'كرسبي': ['كرسبي', 'crispy', 'كرسبيه'],
    'زنجر': ['زنجر', 'زنجير', 'زنجير'],
    'رول': ['رول', 'roll', 'روله'],
    'مشاوي': ['مشاوي', 'مشوي', 'grill', 'مشويات'],
    'برجر': ['برجر', 'برقر', 'برغر'],
    'عصير': ['عصير', 'juice', 'عصائر'],
    'قهوه': ['قهوه', 'قهوة', 'coffee', 'كوفي'],
    'حلو': ['حلو', 'حلويات', 'حلي', 'dessert', 'كيك', 'كيكه'],
    'سمك': ['سمك', 'fish', 'سمكه'],
    'مكرونه': ['مكرونه', 'مكرونة', 'pasta', 'باستا'],
    'شوربه': ['شوربه', 'شوربة', 'soup', 'شية', 'عدس'],
}


def search_food(keyword, limit=8):
    """Search items by name/description/restaurant with Arabic variants."""
    variants = SYNONYMS.get(keyword, [keyword])
    if normalize(keyword) != keyword:
        variants += [normalize(keyword)]
    seen, results = set(), []
    for v in variants:
        qs = (MenuItem.objects
              .filter(Q(name__icontains=v) | Q(description__icontains=v) |
                      Q(restaurant__name__icontains=v),
                      is_available=True, restaurant__is_open=True,
                      restaurant__is_approved=True)
              .select_related('restaurant'))
        for mi in qs:
            if mi.pk not in seen:
                seen.add(mi.pk)
                results.append(mi)
            if len(results) >= limit:
                return [_item_card(mi) for mi in results]
    return [_item_card(mi) for mi in results]


SUGGESTIONS = [
    'إيه أكثر حاجة بتتطلب؟',
    'أسرع مطعم يوصّل',
    'أفضل المطاعم',
    'فيه عروض؟',
    'أرخص الأكل',
    'عندكم حلويات؟',
]


def ask(question):
    """Returns dict: {reply, cards, suggestions}."""
    q = normalize(question)
    cards, reply = [], ''

    if re.search(r'مرحبا|السلام|اهلا|اهلين|هاي|صباح|مساء|هلا', q):
        reply = ('أهلاً بيك في مساعد توصيلنا الذكي! 🤖\n'
                 'أقدر أساعدك تلاقي الأكل المناسب — اسألني عن:\n'
                 '• الأكثر طلباً • الأسرع وصولاً • أفضل المطاعم • العروض والخصومات • أي نوع أكل')

    elif re.search(r'عرض|عروض|خصم|تخفيض|صفقه|صفقة|رخيص|ارخص|اقل سعر|توفير', q):
        cards = offers()
        reply = 'دي أحلى العروض والخصومات المتاحة دلوقتي:' if cards else 'للأسف مفيش عروض حالياً، بس جرب أرخص الأصناف 👇'
        if not cards:
            cards = cheapest_items()

    elif re.search(r'اسرع|سريع|وصول|توصيل|وقت|دقيقه|دقائق|يجي', q):
        cards = fastest_restaurants()
        reply = 'دي أسرع المطاعم في التوصيل حسب طلبات الزباين:'

    elif re.search(r'الكثر|اكثر|مبيع|طلب|شائع|رائج|محبوب|بتطلب|بيطلب', q):
        items = top_ordered_items()
        rests = top_ordered_restaurants()
        reply = 'الأصناف الأكثر طلباً عندنا:'
        cards = items + rests[:2]

    elif re.search(r'افضل|جيد|ممتاز|نصحي|رشح|ترشيح|احسن', q):
        cards = best_rated()
        reply = 'أفضل المطاعم تقييماً من الزباين:'

    elif re.search(r'حلو|حلويات|حلي|كيك|ايس كريم|بوظه|تشيز|مهلبي|بقلاوه', q):
        cards = by_category('dessert')
        reply = 'اختيارات حلوة من عندنا:' if cards else 'جرب قسم المشروبات والعصائر الطازجة 🍹'
        if not cards:
            cards = by_category('drink')

    elif re.search(r'عصير|مشروب|عصاير|كوفي|قهوه|ميلك شيك|عصير', q):
        cards = by_category('drink')
        reply = 'مشروبات وعصائر طازجة:'

    elif re.search(r'برقر|برجر|برغر|بيتزا|شاورما|دجاج|فراخ|فطير|فول|كباب|مشاوي|مشوي|ساندويتش|سندوتش|كرسبي|زنجر|رول|سمك|مكرونه|مكرونة|شوربه|شوربة|عصير|قهوه|حلو|حلويات', q):
        keys = ['برقر', 'برجر', 'برغر', 'بيتزا', 'شاورما', 'دجاج', 'فراخ', 'فطير', 'فول',
                'كباب', 'مشاوي', 'مشوي', 'ساندويتش', 'سندوتش', 'سندويش', 'كرسبي', 'زنجر',
                'رول', 'سمك', 'مكرونه', 'مكرونة', 'شوربه', 'شوربة', 'عصير', 'قهوه', 'حلو', 'حلويات']
        keyword = next((k for k in keys if k in q), q[:10])
        cards = search_food(keyword)
        if cards:
            reply = f'لقيت {len(cards)} نتيجة لـ "{keyword}" — دي أحسن الخيارات:'
        else:
            reply = f'مفيش "{keyword}" في المنيوهات حالياً، بس دي أشهر الأصناف عندنا:'
            cards = top_ordered_items(4)

    elif re.search(r'شكرا|متشكر|تسلم|يعطيك', q):
        reply = 'العفو! 😊 لو محتاج أي حاجة تانية عن الأكل أو المطاعم أنا موجود.'

    else:
        reply = ('أنا مساعدك الذكي للأكل! 🍔 اسألني عن:\n'
                 '• "إيه أكثر حاجة بتتطلب؟"\n'
                 '• "أسرع مطعم يوصّل"\n'
                 '• "أفضل المطاعم"\n'
                 '• "فيه عروض؟"\n'
                 '• أو اكتب نوع الأكل اللي نفسك فيه (برقر، بيتزا، شاورما...)')
        cards = best_rated()[:3]

    return {'reply': reply, 'cards': cards, 'suggestions': SUGGESTIONS}
