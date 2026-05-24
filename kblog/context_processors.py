from django.conf import settings


def site_settings(request):
    return {
        'YANDEX_KEY': getattr(settings, 'YANDEX_MAPS_API_KEY', ''),
        'SITE_URL': getattr(settings, 'SITE_URL', ''),
    }
