import pytest


@pytest.mark.django_db
@pytest.mark.parametrize(
    "old_path,expected_location",
    [
        ("/error-ora-01012/", "/blogs/"),
        ("/analyst-tool-times-out-before-session-timeout/", "/blogs/"),
        ("/how-to-override-the-name-of-recovery-tables/", "/blogs/"),
    ],
)
def test_legacy_redirects(client, seeded, old_path, expected_location):
    response = client.get(old_path)
    assert response.status_code in {301, 302}
    assert expected_location in response["Location"]
