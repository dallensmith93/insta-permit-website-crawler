from insta_permit_crawler.models import NormalizationConfig, PermitRecord, ScrapeConfig, SiteDefinition
from insta_permit_crawler.normalization import normalize_records


def test_normalize_records_maps_status_and_defaults() -> None:
    site = SiteDefinition(
        slug="sample-city",
        display_name="Sample City",
        adapter="api_listing",
        scrape=ScrapeConfig(
            listing_url="https://example.com/permits",
            selectors={"card": "article", "title": "h2"},
        ),
        normalization=NormalizationConfig(
            status_map={"Open": "open"},
            field_map={"jurisdiction": "city_name"},
            defaults={"jurisdiction": "Fallback City"},
        ),
    )
    raw = [
        PermitRecord(
            title="Permit A",
            status="Open",
            source_url="https://example.com/permits/1",
            metadata={"city_name": "Sample City"},
        )
    ]

    normalized = normalize_records(site, raw)

    assert normalized[0].status == "open"
    assert normalized[0].jurisdiction == "Sample City"
    assert normalized[0].source_portal == "sample-city"
