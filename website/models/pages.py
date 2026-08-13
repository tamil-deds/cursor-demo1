from django.contrib import messages
from django.db import models
from django.shortcuts import render
from wagtail.admin.panels import FieldPanel
from wagtail.models import Page

from contact.forms import InquiryForm
from website.models.mixins import IntroBodyMixin


class StandardPage(IntroBodyMixin, Page):
    template = "website/standard_page.html"
    parent_page_types = ["website.HomePage", "website.ListingPage", "website.StandardPage"]
    subpage_types = ["website.StandardPage", "website.StubPage"]


class ListingPage(IntroBodyMixin, Page):
    template = "website/listing_page.html"
    parent_page_types = ["website.HomePage", "website.ListingPage"]
    subpage_types = ["website.StandardPage", "website.ListingPage"]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["child_pages"] = self.get_children().live().specific()
        return context


class StubPage(IntroBodyMixin, Page):
    template = "website/stub_page.html"
    subpage_types = []


class ContactPage(IntroBodyMixin, Page):
    template = "website/contact_page.html"
    map_embed_url = models.URLField(blank=True)
    subpage_types = []

    content_panels = IntroBodyMixin.content_panels + [
        FieldPanel("map_embed_url"),
    ]

    def serve(self, request, *args, **kwargs):
        form = InquiryForm(request.POST or None)
        if request.method == "POST":
            if form.is_valid():
                form.save_inquiry()
                messages.success(
                    request,
                    "Thanks — we received your message and will get back to you shortly.",
                )
                form = InquiryForm()
            else:
                messages.error(request, "Please correct the errors below.")
        context = self.get_context(request)
        context["form"] = form
        return render(request, self.template, context)


class CareersPage(IntroBodyMixin, Page):
    template = "website/careers_page.html"
    subpage_types = []
