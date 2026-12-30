"""Generate the official توصيلنا logo: orange gradient rounded square + bold white T."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(BASE, 'food', 'static', 'food', 'icons')
ANDROID_RES = os.path.join(BASE, 'android_app', 'app', 'src', 'main', 'res')

C1 = (255, 107, 53)   # #ff6b35
C2 = (247, 147, 30)   # #f7931e
WHITE = (255, 255, 255, 255)


def make_logo(size):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    rad = int(size * 0.22)

    # diagonal gradient inside rounded rect
    tile = Image.new('RGBA', (size, size))
    px = tile.load()
    for y in range(size):
        for x in range(size):
            t = (x / size + y / size) / 2
            px[x, y] = tuple(int(C1[i] + (C2[i] - C1[i]) * t) for i in range(3)) + (255,)
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=rad, fill=255)
    img.paste(tile, (0, 0), mask)

    # bold white "T"
    d = ImageDraw.Draw(img)
    font_size = int(size * 0.58)
    font = ImageFont.truetype('arialbd.ttf', font_size)
    bbox = d.textbbox((0, 0), 'T', font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # optically center (T sits slightly high)
    x = (size - tw) / 2 - bbox[0]
    y = (size - th) / 2 - bbox[1] + size * 0.03
    d.text((x, y), 'T', font=font, fill=WHITE)
    return img


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    print('✓', path)


# PWA / web icons
for s, name in [(192, 'icon-192.png'), (512, 'icon-512.png'), (180, 'apple-touch-icon.png'),
                (512, 'logo-512.png'), (1024, 'logo-1024.png')]:
    save(make_logo(s), os.path.join(ICONS, name))

# Android launcher icons (mipmap densities)
for density, px in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96),
                    ('xxhdpi', 144), ('xxxhdpi', 192)]:
    save(make_logo(px), os.path.join(ANDROID_RES, f'mipmap-{density}', 'ic_launcher.png'))
