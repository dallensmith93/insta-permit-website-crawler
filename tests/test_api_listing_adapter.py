import json
from pathlib import Path

import pytest

from insta_permit_crawler.config import Settings
from insta_permit_crawler.models import ApiConfig, NormalizationConfig, ScrapeConfig, SiteDefinition
from insta_permit_crawler.workflows.adapters.api_listing import ApiListingAdapter


@pytest.mark.asyncio
async def test_api_listing_adapter_returns_normalized_records(monkeypatch) -> None:
    payload = json.loads(Path("tests/fixtures/json/api_listing_payload.json").read_text(encoding="utf-8"))
    html = Path("tests/fixtures/html/api_listing_sample.html").read_text(encoding="utf-8")

    async def fake_get_json(self, path, params=None, headers=None):
        return payload

    async def fake_aclose(self):
        return None

    async def fake_fetch_html(url, headers=None, params=None, timeout=30):
        return html

    monkeypatch.setattr("insta_permit_crawler.clients.api.RestClient.get_json", fake_get_json)
    monkeypatch.setattr("insta_permit_crawler.clients.api.RestClient.aclose", fake_aclose)
    monkeypatch.setattr("insta_permit_crawler.workflows.adapters.api_listing.fetch_html", fake_fetch_html)

    site = SiteDefinition(
        slug="sample-city",
        display_name="Sample City",
        adapter="api_listing",
        api=ApiConfig(base_url="https://api.example.com", listing_path="/permits"),
        scrape=ScrapeConfig(
            listing_url="https://example.com/permits",
            selectors={"card": "article", "title": "h2", "status": ".status"},
        ),
        normalization=NormalizationConfig(defaults={"jurisdiction": "Sample City"}),
    )

    result = await ApiListingAdapter().run(site, Settings())

    assert result.status.value in {"success", "partial"}
    assert len(result.normalized_records) == 2
    assert result.api is not None
