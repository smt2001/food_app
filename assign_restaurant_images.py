"""Assign cuisine-matched UNIQUE images to each restaurant."""
import os, urllib.request
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()

from food.models import Restaurant

BASE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(BASE, 'media')
U = 'https://images.unsplash.com/{}?w=900&q=80'

# cuisine -> candidate photo IDs (first working one wins)
MAP = {
    'شلتوت': ['photo-1621263764928-df1444c5e859', 'photo-1600271886742-f049cd451bba',
              'photo-1613478223719-2ab802602423', 'photo-1570197788417-0e82375c9371',
              'photo-1610970881699-44a5587cabec', 'photo-1437418747212-8d9709afab22'],
    'أسيل': ['photo-1509440159596-0249088772ff', 'photo-1482049016688-2d3e1b311543',
             'photo-1565557623262-b51c2513a641', 'photo-1484723091739-30a097e8f929',
             'photo-1493770348161-369560ae357d', 'photo-1525351484163-7529414344d8'],
    'واو بيتزا': ['photo-1513104890138-7c749659a591', 'photo-1565299624946-b28f40a0ae38',
                  'photo-1574071318508-1cdbab80d002', 'photo-1593560708920-61dd98c46a4e',
                  'photo-1628840042765-356cda07504e', 'photo-1565299507177-b0ac66763828'],
    'شاورما': ['photo-1529006557810-274b9b2fc783', 'photo-1541518763669-27fef04b14ea',
               'photo-1593001874117-c99c800e3eb7', 'photo-1601050690597-df0568f70950'],
    'بيج بوي': ['photo-1544025162-d76694265947', 'photo-1546833999-b9f581a1996d',
                'photo-1600891964092-4316c288032e', 'photo-1555939594-58d7cb561ad1',
                'photo-1600891964599-f61ba0e24092'],
    'دكتور برقر': ['photo-1568901346375-23c9450c58cd', 'photo-1550547660-d9450f859349',
                   'photo-1571091718767-18b5b1457add', 'photo-1551782450-a2132b4ba21d',
                   'photo-1586190848861-99aa4a171e90', 'photo-1594212699903-ec8a3eca50f5'],
    'كتاكي': ['photo-1528735602780-2552fd46c7af', 'photo-1550304943-4f24f54ddde9',
              'photo-1607013251379-e6eecfffe234', 'photo-1553979459-d2229ba7433b'],
    'مايسترو': ['photo-1628840042765-356cda07504e', 'photo-1593560708920-61dd98c46a4e',
                 'photo-1574071318508-1cdbab80d002', 'photo-1565299624946-b28f40a0ae38'],
    'هيما كرسبي': ['photo-1598103442097-8b74394b95c6', 'photo-1626082927389-6cd097cdc6ec',
                   'photo-1532550907401-a500c9a57435', 'photo-1604908176997-125f25cc6f3d',
                   'photo-1562967914-608f82629710', 'photo-1626645738196-c2a7c87a8f58'],
    'دكتور فول': ['photo-1547592180-85f173990554', 'photo-1547592166-23ac45744acd',
                  'photo-1547595628-c61a29f496f0', 'photo-1540189549336-e6e99c3679fe',
                  'photo-1546069901-ba9599a7e63c', 'photo-1540420773420-3366772f4999'],
}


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


used_pids = set()
for r in Restaurant.objects.all():
    key = next((k for k in MAP if k in r.name), None)
    if not key:
        print('?? no map for', r.name); continue
    done = False
    for pid in MAP[key]:
        if pid in used_pids:
            continue
        rel = f'restaurants/cuisine_{r.pk}.jpg'
        path = os.path.join(MEDIA, rel)
        if download(pid, path):
            r.image = rel
            r.save(update_fields=['image'])
            used_pids.add(pid)
            print(f'✓ {r.name} -> {pid}')
            done = True
            break
    if not done:
        print('!! no unique photo for', r.name)
print('Done —', len(used_pids), 'unique cuisine images')
