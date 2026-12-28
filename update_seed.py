"""Update existing data: Wad Madani location, prices x3, real Unsplash photos."""
import os, urllib.request
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()

from food.models import Restaurant, MenuItem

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

REST_PHOTO = {
    'أسيل': 'pie', 'هيما': 'chicken', 'واو': 'pizza', 'كتاكي': 'sandwich',
    'شاورما': 'shawarma', 'بيج بوي': 'grill', 'دكتور برقر': 'burger',
    'مايسترو': 'pizza', 'شلتوت': 'drink', 'فول': 'soup',
}

def pick_item_photo(name):
    n = name
    if 'بيتزا' in n: return 'pizza'
    if 'فطيرة' in n: return 'pie'
    if 'شاورما' in n: return 'shawarma'
    if 'رول' in n: return 'shawarma'
    if 'برقر' in n or 'برجر' in n or 'زنجر' in n or 'ساندويتش' in n or 'سوبريم' in n or 'بطاطس' in n: return 'burger' if 'بطاطس' not in n else 'fries'
    if 'كرسبي' in n or 'دجاج' in n or 'فراخ' in n or 'كباب' in n or 'كفته' in n or 'فاهيتا' in n or 'شيش' in n or 'كوارع' in n or 'شية' in n or 'مشوي' in n: return 'chicken'
    if 'آيس كريم' in n: return 'icecream'
    if 'آيس كوفي' in n: return 'coffee'
    if 'تشيز كيك' in n: return 'dessert'
    if 'عصير' in n or 'ليمون' in n or 'منقة' in n: return 'drink'
    if 'فلافل' in n: return 'falafel'
    if 'سلطة' in n or 'عدس' in n or 'فتة فول' in n or 'كوارع' in n or 'شية' in n: return 'salad' if 'فول' not in n and 'كوارع' not in n and 'شية' not in n else 'soup'
    return 'pizza'


def download(key, dest):
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        req = urllib.request.Request(U.format(PHOTOS[key]), headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r, open(dest, 'wb') as f:
            f.write(r.read())
        return True
    except Exception as e:
        print('  ! download failed:', key, e)
        return False


for r in Restaurant.objects.all():
    # location
    r.address = 'ود مدني، السودان'
    if 'ود مدني' not in r.description:
        r.description = (r.description or '') + ' — ود مدني'
    # restaurant photo
    key = next((v for k, v in REST_PHOTO.items() if k in r.name), 'pizza')
    rimg = f'restaurants/photo_{key}.jpg'
    rpath = os.path.join(MEDIA, rimg)
    if not os.path.exists(rpath):
        download(key, rpath)
    if os.path.exists(rpath):
        r.image = rimg
    r.save()

    for item in r.items.all():
        item.price = item.price * 3
        pkey = pick_item_photo(item.name)
        iimg = f'items/photo_{pkey}.jpg'
        ipath = os.path.join(MEDIA, iimg)
        if not os.path.exists(ipath):
            download(pkey, ipath)
        if os.path.exists(ipath):
            item.image = iimg
        item.save()
    print(f'✓ {r.name} — {r.items.count()} items, price x3')

print('Done')
