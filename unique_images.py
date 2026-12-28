"""Assign a UNIQUE Unsplash photo to every restaurant and every menu item."""
import os, urllib.request
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()

from food.models import Restaurant, MenuItem

BASE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(BASE, 'media')
U = 'https://images.unsplash.com/{}?w=800&q=80'

# 70 unique Unsplash food photo IDs
PHOTO_IDS = [
    'photo-1568901346375-23c9450c58cd','photo-1550547660-d9450f859349',
    'photo-1571091718767-18b5b1457add','photo-1551782450-a2132b4ba21d',
    'photo-1586190848861-99aa4a171e90','photo-1594212699903-ec8a3eca50f5',
    'photo-1607013251379-e6eecfffe234','photo-1553979459-d2229ba7433b',
    'photo-1513104890138-7c749659a591','photo-1565299624946-b28f40a0ae38',
    'photo-1574071318508-1cdbab80d002','photo-1593560708920-61dd98c46a4e',
    'photo-1595854341625-f33ee10dbf94','photo-1628840042765-356cda07504e',
    'photo-1565299507177-b0ac66763828','photo-1598103442097-8b74394b95c6',
    'photo-1626082927389-6cd097cdc6ec','photo-1532550907401-a500c9a57435',
    'photo-1604908176997-125f25cc6f3d','photo-1562967914-608f82629710',
    'photo-1626645738196-c2a7c87a8f58','photo-1603360946369-dc9bb6258143',
    'photo-1598515214211-89d3c73ae83b','photo-1610057099443-fde8c4d0f7ff',
    'photo-1544025162-d76694265947','photo-1546833999-b9f581a1996d',
    'photo-1600891964092-4316c288032e','photo-1600891964599-f61ba0e24092',
    'photo-1555939594-58d7cb561ad1','photo-1547592166-23ac45744acd',
    'photo-1547595628-c61a29f496f0','photo-1540189549336-e6e99c3679fe',
    'photo-1546069901-ba9599a7e63c','photo-1540420773420-3366772f4999',
    'photo-1512621776951-a57141f2eefd','photo-1540189549336-e6e99c3679fe',
    'photo-1561758033-d89a9ad46330','photo-1551024506-0bccd828d307',
    'photo-1488477181946-6428a0291777','photo-1565958011703-44f9829ba187',
    'photo-1551024601-bec78aea704b','photo-1571115177098-24ec42ed204d',
    'photo-1485808191679-5f86510681a9','photo-1497034825429-c343d7c6a68f',
    'photo-1560008581-09826d1de69e','photo-1501443762994-82bd5dace89a',
    'photo-1553530666-ba11a7da3888','photo-1541544741938-0af808871cc0',
    'photo-1556679343-c7306c1976bc','photo-1437418747212-8d9709afab22',
    'photo-1621263764928-df1444c5e859','photo-1600271886742-f049cd451bba',
    'photo-1613478223719-2ab802602423','photo-1570197788417-0e82375c9371',
    'photo-1610970881699-44a5587cabec','photo-1622590401543-8173a7dee5a4',
    'photo-1495474472287-4d71bcdd2085','photo-1504630083234-14187a9df0f5',
    'photo-1498804103079-a6351b050096','photo-1442512595331-e89e73853f31',
    'photo-1447933601403-0c6688de566e','photo-1497935586351-b67a49e012bf',
    'photo-1514432324607-a09d9b4aefdd','photo-1501339847302-ac426a4a7cbb',
    'photo-1524350876685-274059332603','photo-1541167760496-1628856ab772',
    'photo-1511920170033-f8396924c348','photo-1495774856032-8b90bbb32b32',
    'photo-1521302080334-4bebac2763a6','photo-1445116572660-236099ec97a0',
    'photo-1504754524776-8f4f37790ca0','photo-1533089860892-a7c6f0a88666',
    'photo-1525351484163-7529414344d8','photo-1484723091739-30a097e8f929',
    'photo-1567620905732-2d1ec7ab7445','photo-1565557623262-b51c2513a641',
    'photo-1506084868230-bb9d95c24759','photo-1528207776546-365bb710ee93',
    'photo-1482049016688-2d3e1b311543','photo-1493770348161-369560ae357d',
    'photo-1561651823-34feb02250e4','photo-1593001874117-c99c800e3eb7',
    'photo-1601050690597-df0568f70950','photo-1596797038530-2c107229654b',
    'photo-1608039829572-78524f79c4c7','photo-1585937421612-70a008356fbe',
    'photo-1577805947697-89e18249d767','photo-1601050690117-94f5f6f6a2d5',
    'photo-1626074353765-517a681e40be','photo-1529006557810-274b9b2fc783',
    'photo-1563805042-7684c019e1cb','photo-1541518763669-27fef04b14ea',
    'photo-1573080496219-bb080dd4f877','photo-1509440159596-0249088772ff',
    'photo-1547592180-85f173990554','photo-1528735602780-2552fd46c7af',
    'photo-1572490122747-3968b75cc699','photo-1509042239860-f550ce710b93',
    'photo-1544145945-f90425340c7e','photo-1578985545062-69928b1d9587',
]
# dedupe preserving order
seen = set(); PHOTO_IDS = [p for p in PHOTO_IDS if not (p in seen or seen.add(p))]


def download(pid, dest):
    try:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        req = urllib.request.Request(U.format(pid), headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20) as r, open(dest, 'wb') as f:
            data = f.write(r.read())
        return os.path.getsize(dest) > 5000
    except Exception as e:
        print('  ! fail', pid, e)
        return False


pool = iter(PHOTO_IDS)
used = set()

def next_photo():
    for pid in pool:
        if pid not in used:
            used.add(pid)
            return pid
    return None


# Restaurants first (10)
rests = list(Restaurant.objects.all())
for i, r in enumerate(rests):
    pid = next_photo()
    if not pid:
        print('!! not enough photos for restaurants'); break
    rel = f'restaurants/u{i+1}.jpg'
    path = os.path.join(MEDIA, rel)
    if download(pid, path):
        r.image = rel
        r.save(update_fields=['image'])
        print(f'✓ {r.name} -> {pid}')

# Items (50) — continue pool
for i, item in enumerate(MenuItem.objects.select_related('restaurant').all(), 1):
    pid = next_photo()
    if not pid:
        print('!! not enough photos for items'); break
    rel = f'items/u{i}.jpg'
    path = os.path.join(MEDIA, rel)
    if download(pid, path):
        item.image = rel
        item.save(update_fields=['image'])
print(f'Done — {len(used)} unique photos used')
