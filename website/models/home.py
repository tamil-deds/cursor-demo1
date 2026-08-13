from django.db import models
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.fields import RichTextField
from wagtail.models import Page


class HomePage(Page):
    hero_heading = models.CharField(max_length=200, blank=True)
    hero_subheading = RichTextField(blank=True)
    hero_cta_label = models.CharField(max_length=80, default="Talk with us")
    hero_cta_url = models.CharField(max_length=200, default="/contact-us/")
    offerings_heading = models.CharField(max_length=120, default="What we offer")
    offerings_intro = RichTextField(blank=True)
    alliances_heading = models.CharField(max_length=120, default="Business alliances")
    alliances_intro = RichTextField(blank=True)
    solutions_heading = models.CharField(max_length=120, default="Use cases and solutions")
    clients_heading = models.CharField(max_length=120, default="Our clients")

    max_count = 1
    parent_page_types = ["wagtailcore.Page"]
    subpage_types = [
        "website.ListingPage",
        "website.StandardPage",
        "website.ContactPage",
        "website.CareersPage",
        "website.StubPage",
    ]

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_heading"),
                FieldPanel("hero_subheading"),
                FieldPanel("hero_cta_label"),
                FieldPanel("hero_cta_url"),
            ],
            heading="Hero",
        ),
        MultiFieldPanel(
            [
                FieldPanel("offerings_heading"),
                FieldPanel("offerings_intro"),
            ],
            heading="Offerings",
        ),
        MultiFieldPanel(
            [
                FieldPanel("alliances_heading"),
                FieldPanel("alliances_intro"),
            ],
            heading="Alliances",
        ),
        FieldPanel("solutions_heading"),
        FieldPanel("clients_heading"),
    ]

    def get_context(self, request, *args, **kwargs):
        from website.models.pages import ListingPage, StandardPage

        context = super().get_context(request, *args, **kwargs)
        offerings_index = ListingPage.objects.live().child_of(self).filter(slug="what-we-offer").first()
        solutions_index = ListingPage.objects.live().filter(slug="industry-solutions").first()
        alliances_index = ListingPage.objects.live().child_of(self).filter(slug="business-alliances").first()
        context["offering_pages"] = (
            list(offerings_index.get_children().live().specific()) if offerings_index else []
        )
        context["solution_pages"] = (
            list(solutions_index.get_children().live().specific()) if solutions_index else []
        )
        context["alliance_pages"] = (
            list(alliances_index.get_children().live().specific()) if alliances_index else []
        )
        context["clients_page"] = StandardPage.objects.live().filter(slug="our-clients").first()
        return context
