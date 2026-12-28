"""Assign cuisine-matched UNIQUE images to each menu item."""
import os, urllib.request
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()

from food.models import MenuItem

BASE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(BASE, 'media')
U = 'https://images.unsplash.com/{}?w=700&q=80'

# pids already used by restaurant images — must NOT reuse
RESTAURANT_PIDS = {
    'photo-1621263764928-df1444c5e859', 'photo-1509440159596-0249088772ff',
    'photo-1544025162-d76694265947', 'photo-1568901346375-23c9450c58cd',
    'photo-1547592180-85f173990554', 'photo-1529006557810-274b9b2fc783',
    'photo-1528735602780-2552fd46c7af', 'photo-1628840042765-356cda07504e',
    'photo-1598103442097-8b74394b95c6', 'photo-1513104890138-7c749659a591',
}

POOL = {
    'drink': ['photo-1600271886742-f049cd451bba', 'photo-1613478223719-2ab802602423',
              'photo-1570197788417-0e82375c9371', 'photo-1610970881699-44a5587cabec',
              'photo-1437418747212-8d9709afab22', 'photo-1553530666-ba11a7da3888',
              'photo-1497534446932-c925b458314e', 'photo-1572490122747-3968b75cc699',
              'photo-1610832958506-aa56368176cf', 'photo-1621263764928-df1444c5e859'],
    'dessert': ['photo-1563805042-7684c019e1cb', 'photo-1551024506-0bccd828d307',
                'photo-1560008581-09826d1de69e', 'photo-1488900128323-21503983a07e',
                'photo-1497034825429-c343d7c6a68f', 'photo-1578985545062-69928b1d9587',
                'photo-1533134242443-d4fd215305ad', 'photo-1488477181946-6428a0291777',
                'photo-1565958011703-44f9829ba187', 'photo-1488477181946-6428a0291777'],
    'falafel': ['photo-1511690743698-d9d85f2fbf38', 'photo-1541518763669-27fef04b14ea',
                'photo-1593001874117-c99c800e3eb7', 'photo-1601050690597-df0568f70950',
                'photo-1563379091339-03b21ab4a4f8', 'photo-1511690656952-34342bb7c2f2'],
    'fries': ['photo-1573080496219-bb080dd4f877', 'photo-1541592106381-b31e9677c0e5',
              'photo-1630383249896-424e482df921', 'photo-1576107232684-1279f390859f',
              'photo-1551782450-a2132b4ba21d'],
    'grill': ['photo-1546833999-b9f581a1996d', 'photo-1555939594-58d7cb561ad1',
              'photo-1600891964092-4316c288032e', 'photo-1600891964599-f61ba0e24092',
              'photo-1529193591184-b1d58069ecdd', 'photo-1599487488170-d11ec9c172f0',
              'photo-1603360946369-dc9bb6258143', 'photo-1558030006-450675393462',
              'photo-1544025162-d76694265947', 'photo-1551218808-94e220e084d2'],
    'burger': ['photo-1550547660-d9450f859349', 'photo-1571091718767-18b5b1457add',
               'photo-1551782450-a2132b4ba21d', 'photo-1586190848861-99aa4a171e90',
               'photo-1594212699903-ec8a3eca50f5', 'photo-1572802419224-296b0aeee0d9',
               'photo-1550317138-10000687a72b', 'photo-1571091718767-18b5b1457add',
               'photo-1551782450-a2132b4ba21d', 'photo-1586190848861-99aa4a171e90'],
    'soup': ['photo-1547592166-23ac45744acd', 'photo-1547595628-c61a29f496f0',
             'photo-1540189549336-e6e99c3679fe', 'photo-1546069901-ba9599a7e63c',
             'photo-1540420773420-3366772f4999', 'photo-1604908176997-125f25cc6f3d',
             'photo-1547592180-85f173990554', 'photo-1540189549336-e6e99c3679fe'],
    'salad': ['photo-1512621776951-a57141f2eefd', 'photo-1490645935967-10de6ba17061',
              'photo-1546069901-ba9599a7e63c', 'photo-1604908176997-125f25cc6f3d',
              'photo-1540420773420-3366772f4999', 'photo-1512621776951-a57141f2eefd'],
    'shawarma': ['photo-1593001874117-c99c800e3eb7', 'photo-1601050690597-df0568f70950',
                 'photo-1626082927389-6cd097cdc6ec', 'photo-1626645738196-c2a7c87a8f58',
                 'photo-1562967914-608f82629710', 'photo-1532550907401-a500c9a57435',
                 'photo-1529006557810-274b9b2fc783', 'photo-1541518763669-27fef04b14ea'],
    'crispy': ['photo-1626645738196-c2a7c87a8f58', 'photo-1562967914-608f82629710',
               'photo-1532550907401-a500c9a57435', 'photo-1626082927389-6cd097cdc6ec',
               'photo-1604908176997-125f25cc6f3d', 'photo-1626082927389-6cd097cdc6ec'],
    'sandwich': ['photo-1528735602780-2552fd46c7af', 'photo-1550304943-4f24f54ddde9',
                 'photo-1607013251379-e6e99c3679fe', 'photo-1553979459-d2229ba7433b',
                 'photo-1528735602780-2552fd46c7af', 'photo-1550304943-4f24f54ddde9'],
    'roll': ['photo-1628840042765-356cda07504e', 'photo-1593560708920-61dd98c46a4e',
             'photo-1574071318508-1cdbab80d002', 'photo-1565299624946-b28f40a0ae38',
             'photo-1628840042765-356cda07504e', 'photo-1593560708920-61dd98c46a4e'],
    'pizza': ['photo-1565299624946-b28f40a0ae38', 'photo-1574071318508-1cdbab80d002',
              'photo-1593560708920-61dd98c46a4e', 'photo-1628840042765-356cda07504e',
              'photo-1513104890138-7c749659a591', 'photo-1565299507177-b0ac66763828',
              'photo-1574071318508-1cdbab80d002', 'photo-1565299624946-b28f40a0ae38'],
}

FALLBACK = ['photo-1504674900247-0877df9cc836', 'photo-1414235077428-338989a2e8c0',
            'photo-1476224203421-9ac39bcb3327', 'photo-1552566626-52f8b828add9',
            'photo-1466978913421-dad2ebd01d17', 'photo-1504754524776-8f4f37790ca0',
            'photo-1478144592103-25e218a6489b', 'photo-1498837167922-ddd27525d352',
            'photo-1540189549336-e6e99c3679fe', 'photo-1546069901-ba9599a7e63c',
            'photo-1512621776951-a57141f2eefd', 'photo-1490645935967-10de6ba17061',
            'photo-1547592166-23ac45744acd', 'photo-1547595628-c61a29f496f0',
            'photo-1604908176997-125f25cc6f3d', 'photo-1540420773420-3366772f4999']


def classify(item):
    n = item.name
    if item.category == 'drink' or 'عصير' in n or 'آيس كوفي' in n or 'بالنعناع' in n or 'بالحليب' in n:
        return 'drink'
    if item.category == 'dessert' or 'آيس كريم' in n or 'تشيز' in n:
        return 'dessert'
    if 'فطيرة' in n or 'فلافل' in n:
        return 'falafel'
    if 'بطاطس' in n:
        return 'fries'
    if 'برقر' in n or 'برجر' in n:
        return 'burger'
    if 'فول' in n or 'كوارع' in n or 'شية' in n or 'عدس' in n or 'فتة' in n:
        return 'soup'
    if 'سلطة' in n:
        return 'salad'
    if 'شاورما' in n:
        return 'shawarma'
    if 'كرسبي' in n or 'زنجر' in n or 'دجاج' in n:
        return 'crispy'
    if 'ساندويتش' in n or 'سوبريم' in n or 'أطفال' in n or 'ماكس' in n:
        return 'sandwich'
    if 'رول' in n:
        return 'roll'
    if 'بيتزا' in n:
        return 'pizza'
    return 'grill'  # فاهيتا، شيش طاووق، كباب، كفته، مشوي


def download(pid, dest):
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        req = urllib.request.Request(U.format(pid), headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r, open(dest, 'wb') as f:
            f.write(r.read())
        return os.path.getsize(dest) > 5000
    except Exception as e:
        print('  ! fail', pid, e)
        return False


used = set()
for item in MenuItem.objects.select_related('restaurant').order_by('restaurant__name', 'pk'):
    group = classify(item)
    candidates = [p for p in POOL.get(group, []) if p not in RESTAURANT_PIDS]
    candidates += [p for p in FALLBACK if p not in RESTAURANT_PIDS]
    done = False
    for pid in candidates:
        if pid in used:
            continue
        rel = f'items/item_{item.pk}.jpg'
        if download(pid, os.path.join(MEDIA, rel)):
            item.image = rel
            item.save(update_fields=['image'])
            used.add(pid)
            print(f'✓ [{group}] {item.restaurant.name} / {item.name} -> {pid}')
            done = True
            break
    if not done:
        print('!! NO PHOTO for', item.name)
print('Done —', len(used), 'unique item images')
