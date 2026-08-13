import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_healthz_ok(client, seeded):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.django_db
def test_robots_txt(client, seeded):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert b"Disallow: /admin/" in response.content
    assert b"Sitemap:" in response.content
