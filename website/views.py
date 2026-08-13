from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.db import connection


def healthz(_request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})


def robots_txt(_request):
    sitemap_base = settings.WAGTAILADMIN_BASE_URL.rstrip("/")
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /django-admin/\n"
        f"Sitemap: {sitemap_base}/sitemap.xml\n"
    )
    return HttpResponse(body, content_type="text/plain")
