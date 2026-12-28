"""Assign SVG food images to seeded restaurants/items by keyword."""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')
django.setup()
from food.models import Restaurant, MenuItem

def pick(name):
    n = name
    if 'بيتزا' in n or 'فطيرة' in n or 'رول' in n and 'بيتزا' in n: return 'pizza.svg'
    if 'رول' in n: return 'shawarma.svg'
    if 'برقر' in n or 'برجر' in n or 'زنجر' in n or 'ساندويتش' in n or 'سوبريم' in n: return 'burger.svg'
    if 'شاورما' in n: return 'shawarma.svg'
    if 'كرسبي' in n or 'دجاج' in n or 'فراخ' in n or 'كباب' in n or 'كفته' in n or 'فاهيتا' in n or 'شيش' in n or 'كوارع' in n or 'شية' in n or 'مشوي' in n: return 'chicken.svg'
    if 'آيس كريم' in n or 'آيس كوفي' in n: return 'icecream.svg'
    if 'تشيز كيك' in n: return 'dessert.svg'
    if 'عصير' in n or 'ليمون' in n or 'منقة' in n: return 'drink.svg'
    if 'فلافل' in n: return 'falafel.svg'
    if 'سلطة' in n or 'عدس' in n or 'فتة فول' in n: return 'salad.svg'
    if 'بطاطس' in n: return 'burger.svg'
    return 'pizza.svg'

rest_imgs = ['pizza.svg', 'chicken.svg', 'burger.svg', 'shawarma.svg', 'drink.svg',
             'chicken.svg', 'burger.svg', 'pizza.svg', 'dessert.svg', 'salad.svg']

for i, r in enumerate(Restaurant.objects.all()):
    img = rest_imgs[i % len(rest_imgs)]
    r.image = f'items/{img}'
    r.save(update_fields=['image'])
    for item in r.items.all():
        item.image = f'items/{pick(item.name)}'
        item.save(update_fields=['image'])
    print(f'{r.name}: {r.items.count()} items')

print('Done —', MenuItem.objects.exclude(image='').count(), 'items with images')
