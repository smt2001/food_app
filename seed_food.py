"""Seed 10 restaurants with 5 items each + real food photos from Unsplash."""
import os, urllib.request
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()

from food.models import Restaurant, MenuItem, Order

BASE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(BASE, 'media')

U = 'https://images.unsplash.com/{}?w=800&q=80'
PHOTOS = {
    'burger': 'photo-1568901346375-23c9450c58cd',
    'pizza': 'photo-1513104890138-7c749659a591',
    'chicken': 'photo-1598103442097-8b74394b95c6',
    'drink': 'photo-1544145945-f90425340c7e',
    'dessert': 'photo-1578985545062-69928b1d9587',
    'salad': 'photo-1512621776951-a57141f2eefd',
    'shawarma': 'photo-1529006557810-274b9b2fc783',
    'icecream': 'photo-1563805042-7684c019e1cb',
    'falafel': 'photo-1541518763669-27fef04b14ea',
    'fries': 'photo-1573080496219-bb080dd4f877',
    'pie': 'photo-1509440159596-0249088772ff',
    'soup': 'photo-1547592180-85f173990554',
    'grill': 'photo-1544025162-d76694265947',
    'sandwich': 'photo-1528735602780-2552fd46c7af',
    'milkshake': 'photo-1572490122747-3968b75cc699',
    'coffee': 'photo-1509042239860-f550ce710b93',
}

# (name, desc, cuisine, restaurant_photo, [(item, price, category, photo_key)])
DATA = [
    ('مطعم أسيل', 'فطائر شامية طازجة على الفحم', 'فطائر شامية', 'pie', [
        ('فطيرة شامية بالفراخ', 10500, 'meal', 'chicken'),
        ('فطيرة شامية هوت دوق', 9000, 'meal', 'sandwich'),
        ('آيس كريم', 2400, 'dessert', 'icecream'),
        ('فلافل', 1500, 'meal', 'falafel'),
        ('بطاطس', 2100, 'meal', 'fries'),
    ]),
    ('مطعم هيما كرسبي', 'كرسبي ووجبات سريعة شهية', 'وجبات سريعة', 'chicken', [
        ('كرسبي عادي', 7500, 'meal', 'chicken'),
        ('كرسبي جامبو', 12000, 'meal', 'chicken'),
        ('زنجر عادي', 6000, 'meal', 'burger'),
        ('زنجر جامبو', 10500, 'meal', 'burger'),
        ('وجبة دجاج (10 قطع)', 15000, 'meal', 'grill'),
    ]),
    ('مطعم واو بيتزا', 'بيتزا إيطالية أصلية', 'بيتزا', 'pizza', [
        ('بيتزا هوت دوق', 13500, 'meal', 'pizza'),
        ('بيتزا فراخ', 12000, 'meal', 'pizza'),
        ('بيتزا مارتديلا', 15000, 'meal', 'pizza'),
        ('بيتزا مارغريتا', 10500, 'meal', 'pizza'),
        ('بيتزا مشكلة', 18000, 'meal', 'pizza'),
    ]),
    ('مطعم كتاكي', 'ساندويتشات ووجبات أطفال', 'ساندويتشات', 'sandwich', [
        ('ساندويتش ماكس تشكن برقر', 9000, 'meal', 'burger'),
        ('سوبريم', 10500, 'meal', 'burger'),
        ('وجبة أطفال', 7500, 'meal', 'burger'),
        ('عصير فراولة بالحليب', 3600, 'drink', 'milkshake'),
        ('آيس كوفي', 3000, 'drink', 'coffee'),
    ]),
    ('مطعم شاورما دونا', 'أشهر الشاورما في المدينة', 'شاورما', 'shawarma', [
        ('شاورما عادي', 4500, 'meal', 'shawarma'),
        ('شاورما جامبو', 7500, 'meal', 'shawarma'),
        ('شاورما عربي', 6000, 'meal', 'shawarma'),
        ('كرسبي جامبو', 12000, 'meal', 'chicken'),
        ('كرسبي عادي', 7500, 'meal', 'chicken'),
    ]),
    ('مطعم بيج بوي', 'مشويات ومشاوي فاخرة', 'مشويات', 'grill', [
        ('فاهيتا', 13500, 'meal', 'grill'),
        ('شيش طاووق', 12000, 'meal', 'chicken'),
        ('كباب', 15000, 'meal', 'grill'),
        ('كفته', 13500, 'meal', 'grill'),
        ('دجاج مشوي', 16500, 'meal', 'chicken'),
    ]),
    ('مطعم دكتور برقر', 'برقر فاخر بأنواع متعددة', 'برقر', 'burger', [
        ('برقر باربيكيو', 10500, 'meal', 'burger'),
        ('برقر كلاسيك', 9000, 'meal', 'burger'),
        ('برقر هلابينو', 12000, 'meal', 'burger'),
        ('برقر سبيشل', 13500, 'meal', 'burger'),
        ('برقر تربل', 15000, 'meal', 'burger'),
    ]),
    ('مطعم مايسترو', 'رولهات ووجبات إيطالية', 'رولهات', 'pizza', [
        ('كرسبي رول', 9000, 'meal', 'chicken'),
        ('هوت دوق رول', 7500, 'meal', 'sandwich'),
        ('مارتيدلا رول', 10500, 'meal', 'pizza'),
        ('برجر مايسترو', 12000, 'meal', 'burger'),
        ('بيتزا مايسترو', 13500, 'meal', 'pizza'),
    ]),
    ('عصائر شلتوت', 'عصائر طازجة وحلويات', 'عصائر', 'drink', [
        ('فراولة بالحليب', 3600, 'drink', 'milkshake'),
        ('منقة بالحليب', 3000, 'drink', 'milkshake'),
        ('ليمون بالنعناع', 2400, 'drink', 'drink'),
        ('آيس كوفي', 3000, 'drink', 'coffee'),
        ('تشيز كيك', 7500, 'dessert', 'dessert'),
    ]),
    ('مطعم دكتور فول', 'فول ومشويات شرقية', 'فول', 'soup', [
        ('فتة فول', 4500, 'meal', 'soup'),
        ('كوارع', 9000, 'meal', 'soup'),
        ('شية', 6000, 'meal', 'soup'),
        ('عدس', 3000, 'meal', 'soup'),
        ('سلطة', 2400, 'meal', 'salad'),
    ]),
]


def download(url, dest):
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r, open(dest, 'wb') as f:
            f.write(r.read())
        return True
    except Exception as e:
        print('  ! download failed:', e)
        return False


if Order.objects.exists():
    print('Orders exist — skipping seed to protect data.')
    raise SystemExit

Restaurant.objects.all().delete()

for idx, (name, desc, cuisine, rphoto, items) in enumerate(DATA, 1):
    rimg = f'restaurants/r{idx}.jpg'
    rpath = os.path.join(MEDIA, rimg)
    if not os.path.exists(rpath):
        download(U.format(PHOTOS[rphoto]), rpath)

    restaurant = Restaurant.objects.create(
        name=name, description=f'{desc} — {cuisine} في ود مدني',
        phone=f'091{idx}{idx}{idx}{idx}{idx}{idx}',
        address='ود مدني، السودان',
        rating=4.0 + (idx % 10) / 10,
        image=rimg if os.path.exists(rpath) else '',
    )
    for iname, price, cat, pkey in items:
        iimg = f'items/r{idx}_{pkey}.jpg'
        ipath = os.path.join(MEDIA, iimg)
        if not os.path.exists(ipath):
            download(U.format(PHOTOS[pkey]), ipath)
        MenuItem.objects.create(
            restaurant=restaurant, name=iname, price=price,
            category=cat, description=f'{iname} من {name}',
            image=iimg if os.path.exists(ipath) else '',
        )
    print(f'✓ {name} — {len(items)} أصناف')

print('\nDone! Restaurants:', Restaurant.objects.count(), '| Items:', MenuItem.objects.count())
