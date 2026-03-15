from insta_permit_crawler.automation.browser import PlaywrightSession
from insta_permit_crawler.clients.api import RestClient
from insta_permit_crawler.config import ResolvedCredentials, Settings
from insta_permit_crawler.models import (
    ApiResult,
    BrowserResult,
    RunStatus,
    ScrapeResult,
    SiteDefinition,
    SiteRunResult,
)
from insta_permit_crawler.normalization import normalize_records
from insta_permit_crawler.scraping.extractor import build_scrape_result, fetch_html
from insta_permit_crawler.storage.artifacts import ArtifactStore
from insta_permit_crawler.workflows.adapters.base import PortalAdapter


class PublicListingAdapter(PortalAdapter):
    name = "public_listing"

    async def run(
        self,
        site: SiteDefinition,
        settings: Settings,
        credentials: ResolvedCredentials | None = None,
        artifact_store: ArtifactStore | None = None,
        run_id: str | None = None,
    ) -> SiteRunResult:
        errors: list[str] = []
        api_result: ApiResult | None = None
        browser_result: BrowserResult | None = None
        scrape_result: ScrapeResult | None = None

        if site.api:
            api_token = settings.api_token
            if credentials and credentials.api_token:
                api_token = credentials.api_token
            api_settings = settings.model_copy(
                update={"api_base_url": str(site.api.base_url), "api_token": api_token}
            )
            client = RestClient(api_settings, extra_headers=site.api.headers | site.headers)
            try:
                payload = await client.get_json(site.api.listing_path)
                api_result = ApiResult(
                    endpoint=site.api.listing_path,
                    payload=payload,
                    raw_payload=payload,
                )
            except Exception as exc:
                errors.append(f"api: {exc}")
            finally:
                await client.aclose()

        try:
            html = await fetch_html(
                str(site.scrape.listing_url),
                headers=site.headers,
                timeout=settings.default_timeout,
            )
            scrape_result = build_scrape_result(
                html,
                source_url=str(site.scrape.listing_url),
                selectors=site.scrape.selectors,
            )
        except Exception as exc:
            errors.append(f"scrape: {exc}")

        if site.browser and site.browser.steps:
            try:
                failure_screenshot_path = None
                if artifact_store and run_id and site.browser.capture_failure_screenshot:
                    failure_screenshot_path = artifact_store.browser_artifact_path(
                        run_id, site.slug, "failure.png"
                    )
                async with PlaywrightSession(settings, site.browser) as session:
                    page = await session.new_page()
                    await page.goto(str(site.browser.start_url))
                    browser_result = await session.run_steps(
                        page,
                        site.browser.steps,
                        failure_screenshot_path=failure_screenshot_path,
                    )
                    if browser_result.error:
                        if browser_result.screenshot_path:
                            errors.append(
                                "browser: workflow failed and failure screenshot was captured"
                            )
                        else:
                            errors.append(f"browser: {browser_result.error}")
            except Exception as exc:
                errors.append(f"browser: {exc}")

        status = RunStatus.SUCCESS if not errors else RunStatus.PARTIAL
        if errors and not api_result and not scrape_result and not browser_result:
            status = RunStatus.FAILED

        return SiteRunResult(
            site=site.slug,
            display_name=site.display_name,
            status=status,
            adapter=self.name,
            api=api_result,
            scrape=scrape_result,
            browser=browser_result,
            normalized_records=normalize_records(site, scrape_result.records if scrape_result else []),
            errors=errors,
        )
