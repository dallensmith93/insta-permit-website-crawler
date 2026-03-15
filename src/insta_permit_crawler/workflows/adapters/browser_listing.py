from insta_permit_crawler.automation.browser import PlaywrightSession
from insta_permit_crawler.config import ResolvedCredentials, Settings
from insta_permit_crawler.models import BrowserResult, RunStatus, SiteDefinition, SiteRunResult
from insta_permit_crawler.normalization import normalize_records
from insta_permit_crawler.scraping.extractor import build_scrape_result
from insta_permit_crawler.storage.artifacts import ArtifactStore
from insta_permit_crawler.workflows.adapters.base import PortalAdapter


class BrowserListingAdapter(PortalAdapter):
    name = "browser_listing"

    async def run(
        self,
        site: SiteDefinition,
        settings: Settings,
        credentials: ResolvedCredentials | None = None,
        artifact_store: ArtifactStore | None = None,
        run_id: str | None = None,
    ) -> SiteRunResult:
        errors: list[str] = []
        browser_result: BrowserResult | None = None
        scrape_result = None

        if not site.browser:
            return SiteRunResult(
                site=site.slug,
                display_name=site.display_name,
                status=RunStatus.FAILED,
                adapter=self.name,
                errors=["browser: site.browser is required for browser_listing adapter"],
            )

        failure_screenshot_path = None
        if artifact_store and run_id and site.browser.capture_failure_screenshot:
            failure_screenshot_path = artifact_store.browser_artifact_path(
                run_id, site.slug, "failure.png"
            )

        try:
            async with PlaywrightSession(settings, site.browser) as session:
                page = await session.new_page()
                await page.goto(str(site.browser.start_url))
                browser_result = await session.run_steps(
                    page,
                    site.browser.steps,
                    failure_screenshot_path=failure_screenshot_path,
                )
                html = await page.content()
                scrape_result = build_scrape_result(
                    html,
                    source_url=page.url,
                    selectors=site.scrape.selectors,
                )
                if browser_result.error:
                    errors.append(f"browser: {browser_result.error}")
        except Exception as exc:
            errors.append(f"browser: {exc}")

        normalized_records = normalize_records(site, scrape_result.records if scrape_result else [])
        status = RunStatus.SUCCESS if not errors else RunStatus.PARTIAL
        if errors and not browser_result and not normalized_records:
            status = RunStatus.FAILED

        return SiteRunResult(
            site=site.slug,
            display_name=site.display_name,
            status=status,
            adapter=self.name,
            scrape=scrape_result,
            browser=browser_result,
            normalized_records=normalized_records,
            errors=errors,
        )
