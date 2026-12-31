"""
WSGI config for food_delivery project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'food_delivery.settings')


def _seed_if_empty():
    """Auto-load demo data on first boot (idempotent — skips when DB has data)."""
    try:
        import django
        django.setup()
        from django.core.management import call_command
        from food.models import Restaurant
        if not Restaurant.objects.exists():
            if os.path.exists('data.json'):
                print('[seed] DB empty — loading data.json fixtures...')
                call_command('loaddata', 'data.json', verbosity=1)
                print('[seed] done')
            else:
                print('[seed] data.json not found — skipping')
    except Exception as e:
        print('[seed] skipped:', e)


_seed_if_empty()

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
