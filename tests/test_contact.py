import pytest
from django.core import mail

from contact.models import Inquiry


@pytest.mark.django_db
def test_contact_form_stores_inquiry_and_emails(client, seeded):
    response = client.post(
        "/contact-us/",
        {
            "name": "Alex Rivera",
            "email": "alex@example.com",
            "phone": "850-555-0100",
            "message": "We need help with MDM.",
            "website": "",
        },
        follow=True,
    )
    assert response.status_code == 200
    inquiry = Inquiry.objects.get(email="alex@example.com")
    assert inquiry.name == "Alex Rivera"
    assert inquiry.emailed is True
    assert len(mail.outbox) == 1
    assert "MDM" in mail.outbox[0].body


@pytest.mark.django_db
def test_contact_form_rejects_honeypot(client, seeded):
    client.post(
        "/contact-us/",
        {
            "name": "Bot",
            "email": "bot@example.com",
            "message": "spam",
            "website": "http://spam.example",
        },
    )
    assert Inquiry.objects.count() == 0
    assert len(mail.outbox) == 0
