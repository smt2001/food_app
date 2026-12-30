"""Generate the Tawsilna final-year project presentation (PowerPoint)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, 'ppt_assets')
LOGO = os.path.join(BASE, 'food', 'static', 'food', 'icons', 'logo-512.png')
OUT = os.path.join(BASE, 'Tawsilna_Presentation.pptx')

ORANGE = RGBColor(0xFF, 0x6B, 0x35)
ORANGE2 = RGBColor(0xF7, 0x93, 0x1E)
NAVY = RGBColor(0x2B, 0x2D, 0x42)
CREAM = RGBColor(0xFF, 0xF8, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0x55, 0x55, 0x66)
GREEN = RGBColor(0x2F, 0x9E, 0x44)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)  # rect
    r.fill.solid(); r.fill.fore_color.rgb = bg
    r.line.fill.background()
    r.shadow.inherit = False
    return s


def textbox(s, l, t, w, h):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    return tf


def para(tf, text, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT,
         space_after=6, first=False, font='Segoe UI'):
    p = tf.paragraphs[0] if first and not tf.paragraphs[0].runs else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    run = p.add_run(); run.text = text
    run.font.size = Pt(size); run.font.bold = bold
    run.font.color.rgb = color; run.font.name = font
    return p


def title_bar(s, title, subtitle=None):
    bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(1.15))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    bar.shadow.inherit = False
    tf = textbox(s, 0.6, 0.12, 12.1, 0.95)
    para(tf, title, size=30, bold=True, color=WHITE, first=True)
    if subtitle:
        para(tf, subtitle, size=13, color=RGBColor(0xFF, 0xB3, 0x8A))
    # orange accent line
    line = s.shapes.add_shape(1, 0, Inches(1.15), prs.slide_width, Inches(0.06))
    line.fill.solid(); line.fill.fore_color.rgb = ORANGE; line.line.fill.background()
    line.shadow.inherit = False


def bullets(s, items, top=1.5, left=0.7, width=12.0, height=5.6, size=18):
    tf = textbox(s, left, top, width, height)
    for i, (head, body) in enumerate(items):
        p = para(tf, f'▸  {head}', size=size, bold=True, color=ORANGE,
                 space_after=2, first=(i == 0))
        if body:
            para(tf, f'     {body}', size=size - 3, color=GRAY, space_after=12)
        else:
            p.space_after = Pt(12)


def card(s, l, t, w, h, title, body, tcolor=NAVY):
    box = s.shapes.add_shape(5, Inches(l), Inches(t), Inches(w), Inches(h))  # rounded rect
    box.fill.solid(); box.fill.fore_color.rgb = CREAM
    box.line.color.rgb = RGBColor(0xEE, 0xDD, 0xCC); box.line.width = Pt(1)
    box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.15); tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.1); tf.margin_bottom = Inches(0.1)
    para(tf, title, size=16, bold=True, color=ORANGE, first=True, space_after=4)
    para(tf, body, size=13, color=GRAY)


# ============ 1. TITLE ============
s = slide(NAVY)
# orange diagonal accent
tri = s.shapes.add_shape(9, Inches(8.6), 0, Inches(4.8), prs.slide_height)
tri.fill.solid(); tri.fill.fore_color.rgb = ORANGE; tri.line.fill.background()
tri.shadow.inherit = False
tri.rotation = 180
s.shapes.add_picture(LOGO, Inches(0.9), Inches(1.5), height=Inches(2.2))
tf = textbox(s, 0.9, 3.9, 11.5, 1.0)
para(tf, 'SMART MOBILE APPLICATION FOR', size=20, color=RGBColor(0xFF, 0xB3, 0x8A), first=True)
para(tf, 'RESTAURANT FOOD DELIVERY', size=34, bold=True, color=WHITE)
para(tf, 'ASSISTED BY AI', size=34, bold=True, color=ORANGE)
tf = textbox(s, 0.9, 5.6, 11.5, 1.6)
para(tf, 'Tawsilna — Integrated Food Ordering, Delivery & AI Assistant Platform',
     size=16, color=WHITE, first=True)
para(tf, 'Final Project Presentation', size=14, color=RGBColor(0xAA, 0xAA, 0xBB))
tf = textbox(s, 0.9, 6.5, 11.5, 0.9)
para(tf, 'بهاء الدين ايهاب باهي   •   علاء الدين عبد الفتاح   •   حسن بابكر حسن',
     size=15, bold=True, color=WHITE, first=True)
para(tf, 'University of Wad Medani Medical Sciences & Technology — Faculty of IT',
     size=13, color=RGBColor(0xFF, 0xB3, 0x8A))

# ============ 2. PROBLEM & SOLUTION ============
s = slide()
title_bar(s, 'Problem & Solution', 'Why Tawsilna?')
tf = textbox(s, 0.7, 1.45, 5.9, 5.5)
para(tf, 'THE PROBLEM', size=18, bold=True, color=ORANGE, first=True)
for t in [
    'Fragmented food ordering via scattered WhatsApp numbers',
    'No unified menus, prices, or order tracking',
    'Slow manual coordination between restaurant, rider & customer',
    'No smart assistant to help customers choose',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=10)
tf = textbox(s, 7.0, 1.45, 5.9, 5.5)
para(tf, 'OUR SOLUTION', size=18, bold=True, color=GREEN, first=True)
for t in [
    'One platform connecting customers, restaurants & riders',
    'Digital menus with real photos, prices & offers',
    'Live order tracking + direct rider WhatsApp contact',
    'Built-in AI assistant for menu guidance & recommendations',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=10)

# ============ 3. KEY FEATURES ============
s = slide()
title_bar(s, 'Key Features', 'What the platform offers')
bullets(s, [
    ('Restaurant Discovery', 'Browse approved restaurants with ratings, cuisine types and real food photography'),
    ('Smart Cart & Checkout', 'Add items from multiple restaurants — orders are split automatically per restaurant'),
    ('Order Tracking', 'Real-time status timeline: pending → confirmed → preparing → out for delivery → delivered'),
    ('Rider Coordination', 'Riders accept orders from a dashboard; customers reach them via WhatsApp in one tap'),
    ('AI Assistant', 'Chat-based helper that understands Arabic food requests and suggests restaurants & dishes'),
    ('Restaurant Management', 'Owners manage menus, prices, offers and incoming orders from a dedicated dashboard'),
    ('Progressive Web App', 'Installable on any phone browser + native Android APK — sessions and cart persist'),
])

# ============ 4. USER ROLES ============
s = slide()
title_bar(s, 'User Roles & Dashboards', 'Four sides of the marketplace')
card(s, 0.6, 1.5, 5.9, 2.6, 'CUSTOMER',
     '• Browse restaurants & menus\n• Cart, checkout & payment method\n• Track orders live\n• AI assistant chat')
card(s, 6.8, 1.5, 5.9, 2.6, 'RIDER (Driver)',
     '• Register with vehicle & phone\n• View available orders\n• Accept & mark delivered\n• Availability toggle')
card(s, 0.6, 4.3, 5.9, 2.6, 'RESTAURANT OWNER',
     '• Register & own a restaurant page\n• Add/edit/delete menu items\n• Update order statuses\n• Sales & revenue stats')
card(s, 6.8, 4.3, 5.9, 2.6, 'SITE ADMIN',
     '• Approve / suspend restaurants\n• Manage rider accounts\n• Monitor all orders\n• Full Django admin panel')

# ============ 5. TECHNOLOGY STACK ============
s = slide()
title_bar(s, 'Technology Stack', 'Built with modern, proven tools')
bullets(s, [
    ('Backend — Django 6 (Python)', 'MTV architecture, session-based cart, role-based dashboards, REST-style JSON APIs for live updates'),
    ('Database — SQLite', 'Lightweight relational DB for users, restaurants, menu items, riders and orders'),
    ('Frontend — Bootstrap 5 RTL + Cairo font', 'Fully Arabic right-to-left responsive UI that works on mobile & desktop'),
    ('Mobile — Android APK (Kotlin)', 'Native Android WebView app with server auto-discovery and back-button navigation'),
    ('PWA — Service Worker + Manifest', 'Installable web app with offline shell caching and app icons'),
    ('AI — Smart Assistant Engine', 'Custom recommendation logic integrated into the platform'),
    ('Deployment — Render', 'Cloud deployment with Procfile, ready for production hosting'),
])

# ============ 6. ARCHITECTURE ============
s = slide()
title_bar(s, 'System Architecture', 'How the pieces connect')
arch = [
    ('ANDROID APP', 'Kotlin WebView\nAPK', ORANGE),
    ('MOBILE BROWSER', 'PWA / Chrome\nInstallable', ORANGE2),
    ('DJANGO SERVER', 'Views · Forms\nSessions · APIs', NAVY),
    ('DATABASE', 'SQLite\nUsers · Orders\nRestaurants', GREEN),
]
x = 0.55
for title, sub, col in arch:
    box = s.shapes.add_shape(5, Inches(x), Inches(2.3), Inches(2.9), Inches(1.7))
    box.fill.solid(); box.fill.fore_color.rgb = col
    box.line.fill.background(); box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.1); tf.margin_top = Inches(0.1)
    para(tf, title, size=15, bold=True, color=WHITE, first=True, align=PP_ALIGN.CENTER)
    para(tf, sub, size=11, color=WHITE, align=PP_ALIGN.CENTER)
    if x < 11.5:
        ar = s.shapes.add_shape(13, Inches(x + 2.95), Inches(2.85), Inches(0.75), Inches(0.6))
        ar.fill.solid(); ar.fill.fore_color.rgb = GRAY; ar.line.fill.background()
        ar.shadow.inherit = False
        ar.rotation = 180
    x += 3.15
tf = textbox(s, 0.7, 4.5, 12.0, 2.6)
para(tf, 'Request flow:', size=16, bold=True, color=NAVY, first=True)
para(tf, 'Customer app / browser  →  Django views & forms  →  SQLite database  →  HTML/JSON response back to the client',
     size=14, color=GRAY)
para(tf, 'Live updates use lightweight JSON endpoints (order status, cart counts) polled by the dashboards.',
     size=14, color=GRAY)
para(tf, 'WhatsApp deep-links connect customers directly with riders — no extra messaging infra needed.',
     size=14, color=GRAY)

# ============ 7. LIVE DEMO — HOME ============
s = slide()
title_bar(s, 'Live Demo — Platform Tour', 'Actual screenshots from the running system')
s.shapes.add_picture(os.path.join(ASSETS, 'home.png'), Inches(0.7), Inches(1.4), width=Inches(7.6))
tf = textbox(s, 8.6, 1.5, 4.2, 5.5)
para(tf, 'Home page shows:', size=16, bold=True, color=ORANGE, first=True)
for t in ['10 seeded restaurants', 'Ratings & cuisine labels', 'Search by name', 'Installable PWA + APK']:
    para(tf, '•  ' + t, size=14, color=NAVY, space_after=10)
para(tf, 'Seeded demo data: 10 restaurants × 5 dishes = 50 menu items with real photos.',
     size=12, color=GRAY)

# ============ 8. LIVE DEMO — MENU & CART ============
s = slide()
title_bar(s, 'Live Demo — Ordering Flow', 'Menu → Cart → Checkout → Tracking')
s.shapes.add_picture(os.path.join(ASSETS, 'restaurant.png'), Inches(0.5), Inches(1.4), width=Inches(6.1))
s.shapes.add_picture(os.path.join(ASSETS, 'cart.png'), Inches(6.9), Inches(1.4), width=Inches(6.1))
tf = textbox(s, 0.7, 6.35, 12.0, 0.9)
para(tf, 'Left: restaurant menu with categories & offer prices   •   Right: cart with quantities and per-restaurant order splitting',
     size=13, color=GRAY, align=PP_ALIGN.CENTER, first=True)

# ============ 9. AI ASSISTANT ============
s = slide(CREAM)
title_bar(s, 'AI Assistant', 'Smart help built into the ordering journey')
tf = textbox(s, 0.7, 1.5, 5.8, 5.5)
para(tf, 'WHAT IT DOES', size=18, bold=True, color=ORANGE, first=True)
for t in [
    'Answers customer questions in Arabic',
    'Suggests dishes & restaurants by craving',
    'Guides users through the ordering steps',
    'Reduces friction for first-time users',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=12)
tf = textbox(s, 7.0, 1.5, 5.8, 5.5)
para(tf, 'WHY IT MATTERS', size=18, bold=True, color=GREEN, first=True)
for t in [
    'Differentiator vs. plain ordering apps',
    'Demonstrates applied AI in a real product',
    'Designed to plug into any LLM backend later',
    'Accessible directly from the navbar',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=12)

# ============ 10. RESULTS & FUTURE ============
s = slide()
title_bar(s, 'Results & Future Work', 'What we achieved — and what is next')
tf = textbox(s, 0.7, 1.45, 5.9, 5.5)
para(tf, 'ACHIEVED', size=18, bold=True, color=GREEN, first=True)
for t in [
    'Full working marketplace end-to-end',
    '4 role-based dashboards',
    'Android APK + installable PWA',
    'Live order tracking & WhatsApp rider link',
    'AI assistant page integrated',
    'Deployed-ready Django backend',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=10)
tf = textbox(s, 7.0, 1.45, 5.9, 5.5)
para(tf, 'FUTURE WORK', size=18, bold=True, color=ORANGE, first=True)
for t in [
    'Online payments (Bank of Khartoum gateway)',
    'GPS live rider tracking on a map',
    'Push notifications for order updates',
    'Multi-city expansion beyond Wad Medani',
    'Connect AI assistant to a real LLM API',
    'Restaurant analytics & reporting',
]:
    para(tf, '•  ' + t, size=15, color=NAVY, space_after=10)

# ============ 11. THANK YOU ============
s = slide(NAVY)
tri = s.shapes.add_shape(9, Inches(8.6), 0, Inches(4.8), prs.slide_height)
tri.fill.solid(); tri.fill.fore_color.rgb = ORANGE; tri.line.fill.background()
tri.shadow.inherit = False
tri.rotation = 180
s.shapes.add_picture(LOGO, Inches(5.55), Inches(1.6), height=Inches(1.8))
tf = textbox(s, 1.0, 3.7, 11.3, 1.5)
para(tf, 'THANK YOU', size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER, first=True)
para(tf, 'Questions & Discussion', size=20, color=ORANGE, align=PP_ALIGN.CENTER)
tf = textbox(s, 1.0, 5.6, 11.3, 1.5)
para(tf, 'Tawsilna — Smart Mobile Application for Restaurant Food Delivery Assisted by AI',
     size=14, color=RGBColor(0xFF, 0xB3, 0x8A), align=PP_ALIGN.CENTER, first=True)
para(tf, 'بهاء الدين ايهاب باهي  •  علاء الدين عبد الفتاح  •  حسن بابكر حسن',
     size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
para(tf, 'University of Wad Medani Medical Sciences & Technology — Faculty of IT',
     size=12, color=RGBColor(0xAA, 0xAA, 0xBB), align=PP_ALIGN.CENTER)

prs.save(OUT)
print('Saved:', OUT, '| slides:', len(prs.slides.__iter__.__self__._sldIdLst))
