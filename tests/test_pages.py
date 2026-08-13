import pytest


@pytest.mark.django_db
def test_home_renders(client, seeded):
    response = client.get("/")
    assert response.status_code == 200
    assert b"BPM BI" in response.content
    assert b"What we offer" in response.content


@pytest.mark.django_db
@pytest.mark.parametrize(
    "path",
    [
        "/about-us/",
        "/what-we-offer/",
        "/what-we-offer/cloud-first/",
        "/what-we-offer/staff-augmentation/",
        "/industry-solutions/",
        "/industry-solutions/data-quality/",
        "/business-alliances/",
        "/business-alliances/red-hat-partner/",
        "/careers/",
        "/contact-us/",
        "/our-clients/",
        "/resources/",
        "/blogs/",
    ],
)
def test_public_pages_ok(client, seeded, path):
    response = client.get(path)
    assert response.status_code == 200


@pytest.mark.django_db
def test_sitemap_includes_home(client, seeded):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert b"about-us" in response.content
