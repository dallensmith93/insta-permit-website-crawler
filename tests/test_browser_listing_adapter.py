from pathlib import Path

import pytest

from insta_permit_crawler.config import Settings
from insta_permit_crawler.models import (
    BrowserConfig,
    BrowserResult,
    BrowserStep,
    NormalizationConfig,
    ScrapeConfig,
    SiteDefinition,
)
from insta_permit_crawler.workflows.adapters.browser_listing import BrowserListingAdapter


class FakePage:
    url = "https://example.com/browser"

    async def goto(self, url):
        self.url = url

    async def content(self):
        return Path("tests/fixtures/html/browser_listing_sample.html").read_text(encoding="utf-8")


class FakeSession:
    def __init__(self, settings, browser_config):
        self.page = FakePage()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return None

    async def new_page(self):
        return self.page

    async def run_steps(self, page, steps, failure_screenshot_path=None):
        return BrowserResult(
            final_url=page.url,
            title="Browser Permit",
            screenshot_path=failure_screenshot_path,
            error="simulated browser failure" if failure_screenshot_path else None,
        )


@pytest.mark.asyncio
async def test_browser_listing_adapter_keeps_normalized_output_on_browser_error(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(
        "insta_permit_crawler.workflows.adapters.browser_listing.PlaywrightSession", FakeSession
    )

    site = SiteDefinition(
        slug="sample-browser-city",
        display_name="Sample Browser City",
        adapter="browser_listing",
        scrape=ScrapeConfig(
            listing_url="https://example.com/browser",
            selectors={"card": "article", "title": "h2", "status": ".status"},
        ),
        browser=BrowserConfig(start_url="https://example.com/browser", steps=[BrowserStep(action="wait_for_selector", value="article")]),
        normalization=NormalizationConfig(defaults={"jurisdiction": "Browser City"}),
    )

    result = await BrowserListingAdapter().run(site, Settings())

    assert result.browser is not None
    assert len(result.normalized_records) == 1
    assert result.status.value in {"success", "partial"}
