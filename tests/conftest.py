from django.core.management import call_command
import pytest


@pytest.fixture
def seeded(db):
    call_command("seed_site")
