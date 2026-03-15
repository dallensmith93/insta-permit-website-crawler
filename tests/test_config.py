from pathlib import Path

from insta_permit_crawler.validation import validate_catalog
from insta_permit_crawler.config import Settings
from insta_permit_crawler.workflows.permit_discovery import load_site_catalog


def test_settings_defaults() -> None:
    settings = Settings()

    assert settings.api_base_url == "https://api.example.com"
    assert settings.headless is True


def test_site_catalog_example_loads() -> None:
    catalog = load_site_catalog(Path("config/sites.example.yaml"))

    assert len(catalog.sites) == 2
    assert catalog.sites[0].adapter == "api_listing"


def test_site_catalog_example_validates() -> None:
    catalog = load_site_catalog(Path("config/sites.example.yaml"))

    assert validate_catalog(catalog, Settings()) == []
