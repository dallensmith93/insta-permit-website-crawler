from pathlib import Path

from bs4 import BeautifulSoup

from insta_permit_crawler.models import NormalizationConfig, PermitRecord, ScrapeConfig, SiteDefinition
from insta_permit_crawler.normalization import normalize_records


def test_fixture_normalization_maps_metadata_fields() -> None:
    html = Path("tests/fixtures/html/api_listing_sample.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for card in soup.select("article"):
        records.append(
            PermitRecord(
                title=card.select_one("h2").get_text(strip=True),
                status=card.select_one(".status").get_text(strip=True),
                source_url="https://example.com/permits",
                metadata={
                    "permit_id": card.get("data-permit-id"),
                    "permit_type": card.get("data-permit-type"),
                    "address": card.get("data-address"),
                    "jurisdiction": card.get("data-jurisdiction"),
                },
            )
        )

    site = SiteDefinition(
        slug="sample-city",
        display_name="Sample City",
        adapter="api_listing",
        scrape=ScrapeConfig(
            listing_url="https://example.com/permits",
            selectors={"card": "article", "title": "h2", "status": ".status"},
        ),
        normalization=NormalizationConfig(
            status_map={"Open": "open", "Closed": "closed"},
            field_map={
                "permit_id": "permit_id",
                "permit_type": "permit_type",
                "address": "address",
                "jurisdiction": "jurisdiction",
            },
            defaults={"jurisdiction": "Fallback City"},
        ),
    )

    normalized = normalize_records(site, records)

    assert normalized[0].permit_id == "A-1"
    assert normalized[0].permit_type == "Building"
    assert normalized[0].status == "open"
    assert normalized[1].status == "closed"
