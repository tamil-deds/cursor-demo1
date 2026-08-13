from urllib.parse import urlparse

from django.conf import settings
from django.core.management.base import BaseCommand
from wagtail.contrib.redirects.models import Redirect
from wagtail.models import Page, Site

from website.models import CareersPage, ContactPage, HomePage, ListingPage, StandardPage, StubPage
from website.seed_data import ABOUT, ALLIANCES, CAREERS, CLIENTS, CONTACT, HOME, OFFERINGS, REDIRECTS, SOLUTIONS, STUBS


def _publish(page, **fields):
    for key, value in fields.items():
        setattr(page, key, value)
    revision = page.save_revision()
    revision.publish()
    return page


def _child(parent, model, slug, **fields):
    existing = parent.get_children().filter(slug=slug).specific().first()
    if existing:
        return _publish(existing, **fields)
    page = model(slug=slug, **fields)
    parent.add_child(instance=page)
    return _publish(page)


class Command(BaseCommand):
    help = "Create the public page tree and legacy URL redirects."

    def add_arguments(self, parser):
        parser.add_argument("--if-empty", action="store_true")
        parser.add_argument("--force", action="store_true")

    def handle(self, *args, **options):
        home = HomePage.objects.filter(depth=2).first()
        if home and options["if_empty"] and not options["force"]:
            self.stdout.write("Site already seeded; skipping.")
            return

        root = Page.get_first_root_node()
        if not home:
            welcome = root.get_children().filter(slug="home").first()
            if welcome and welcome.specific_class is not HomePage:
                welcome.slug = "old-welcome"
                welcome.save()
            home = HomePage(title="BPM BI", slug="home", **HOME)
            root.add_child(instance=home)
            _publish(home)
        else:
            _publish(home, title="BPM BI", **HOME)

        site = Site.objects.filter(is_default_site=True).first()
        parsed = urlparse(settings.WAGTAILADMIN_BASE_URL)
        hostname = parsed.hostname or "localhost"
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        if site:
            stale = site.root_page
            site.root_page = home
            site.site_name = "BPM BI"
            site.hostname = hostname
            site.port = port
            site.save()
            if stale.id != home.id:
                stale.delete()
        else:
            Site.objects.create(
                hostname=hostname,
                port=port,
                root_page=home,
                is_default_site=True,
                site_name="BPM BI",
            )

        offerings = _child(home, ListingPage, "what-we-offer", **OFFERINGS["index"])
        for slug, data in OFFERINGS["children"]:
            _child(offerings, StandardPage, slug, **data)

        solutions = _child(home, ListingPage, "industry-solutions", **SOLUTIONS["index"])
        for slug, data in SOLUTIONS["children"]:
            _child(solutions, StandardPage, slug, **data)

        alliances = _child(home, ListingPage, "business-alliances", **ALLIANCES["index"])
        for slug, data in ALLIANCES["children"]:
            _child(alliances, StandardPage, slug, **data)

        _child(home, StandardPage, "about-us", **ABOUT)
        _child(home, StandardPage, "our-clients", **CLIENTS)
        _child(home, CareersPage, "careers", **CAREERS)
        _child(home, ContactPage, "contact-us", **CONTACT)

        for slug, data in STUBS:
            _child(home, StubPage, slug, **data)

        for old_path, new_path in REDIRECTS:
            normalised = Redirect.normalise_path(old_path)
            existing = Redirect.objects.filter(old_path=normalised, site__isnull=True).first()
            if existing:
                existing.redirect_link = new_path
                existing.is_permanent = True
                existing.save()
            else:
                Redirect.add_redirect(old_path, new_path, is_permanent=True)

        self.stdout.write(self.style.SUCCESS("Seeded BPM BI page tree."))
