import os

from django.conf import settings
from django.test import override_settings
from django.test.client import RequestFactory

from website.middleware import CanonicalHostMiddleware


def test_dev_settings_module():
    assert "config.settings.test" in os.environ.get("DJANGO_SETTINGS_MODULE", "config.settings.test")


def test_company_defaults_present():
    assert settings.COMPANY_EMAIL == "info@bpmbi.com"
    assert "Tallahassee" in settings.COMPANY_ADDRESS


def test_canonical_host_skips_healthz():
    def ok(request):
        class Resp:
            status_code = 200

        return Resp()

    middleware = CanonicalHostMiddleware(ok)
    request = RequestFactory().get("/healthz", HTTP_HOST="bpmbi.com")
    with override_settings(CANONICAL_HOST="www.bpmbi.com", PUBLIC_HOSTS=["bpmbi.com", "www.bpmbi.com"], ALLOWED_HOSTS=["bpmbi.com", "www.bpmbi.com"]):
        response = middleware(request)
    assert response.status_code == 200


def test_canonical_host_redirects_apex():
    middleware = CanonicalHostMiddleware(lambda r: None)
    request = RequestFactory().get("/about-us/", HTTP_HOST="bpmbi.com")
    with override_settings(
        CANONICAL_HOST="www.bpmbi.com",
        PUBLIC_HOSTS=["bpmbi.com", "www.bpmbi.com"],
        ALLOWED_HOSTS=["bpmbi.com", "www.bpmbi.com"],
        DEBUG=False,
    ):
        response = middleware(request)
    assert response.status_code == 301
    assert response["Location"] == "https://www.bpmbi.com/about-us/"
