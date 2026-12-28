"""Generate PWA icons for توصيلنا app."""
import os
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'food', 'static', 'food', 'icons')
os.makedirs(OUT, exist_ok=True)


def make_icon(size, path):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # gradient background (top-left -> bottom-right)
    c1, c2 = (255, 107, 53), (247, 147, 30)
    for y in range(size):
        t = y / size
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        d.line([(0, y), (size, y)], fill=(r, g, b, 255))
    # rounded corners mask
    mask = Image.new('L', (size, size), 0)
    md = ImageDraw.Draw(mask)
    rad = int(size * 0.18)
    md.rounded_rectangle([0, 0, size - 1, size - 1], radius=rad, fill=255)
    img.putalpha(mask)

    d = ImageDraw.Draw(img)
    w = size
    # white bicycle icon
    cx1, cx2 = int(w * 0.32), int(w * 0.68)
    cy = int(w * 0.58)
    r = int(w * 0.14)
    white = (255, 255, 255, 255)
    # wheels
    d.ellipse([cx1 - r, cy - r, cx1 + r, cy + r], outline=white, width=max(3, int(w * 0.035)))
    d.ellipse([cx2 - r, cy - r, cx2 + r, cy + r], outline=white, width=max(3, int(w * 0.035)))
    # frame
    d.line([(cx1, cy), (int(w * 0.5), int(w * 0.38)), (cx2, cy)], fill=white, width=max(4, int(w * 0.04)))
    d.line([(int(w * 0.5), int(w * 0.38)), (int(w * 0.56), cy)], fill=white, width=max(4, int(w * 0.04)))
    d.line([(cx1, cy), (int(w * 0.56), cy)], fill=white, width=max(4, int(w * 0.04)))
    # seat + handle
    d.line([(int(w * 0.5), int(w * 0.38)), (int(w * 0.47), int(w * 0.30))], fill=white, width=max(4, int(w * 0.04)))
    d.line([(cx2, cy), (int(w * 0.72), int(w * 0.30))], fill=white, width=max(4, int(w * 0.04)))
    img.save(path)
    print('✓', path)


make_icon(192, os.path.join(OUT, 'icon-192.png'))
make_icon(512, os.path.join(OUT, 'icon-512.png'))
make_icon(180, os.path.join(OUT, 'apple-touch-icon.png'))
