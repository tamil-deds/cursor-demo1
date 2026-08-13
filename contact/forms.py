from django.conf import settings
from django.core.mail import send_mail
from django.forms import CharField, HiddenInput, ModelForm, ValidationError

from contact.models import Inquiry


class InquiryForm(ModelForm):
    website = CharField(required=False, widget=HiddenInput)

    class Meta:
        model = Inquiry
        fields = ["name", "email", "phone", "message"]

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("website"):
            raise ValidationError("Invalid submission.")
        return cleaned

    def save_inquiry(self):
        inquiry = self.save(commit=False)
        inquiry.save()
        recipients = settings.CONTACT_RECIPIENTS or [settings.COMPANY_EMAIL]
        try:
            send_mail(
                subject=f"Website inquiry from {inquiry.name}",
                message=(
                    f"Name: {inquiry.name}\n"
                    f"Email: {inquiry.email}\n"
                    f"Phone: {inquiry.phone}\n\n"
                    f"{inquiry.message}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )
            inquiry.emailed = True
            inquiry.save(update_fields=["emailed"])
        except Exception:
            # Keep the SQL row even if SMTP is down.
            pass
        return inquiry
