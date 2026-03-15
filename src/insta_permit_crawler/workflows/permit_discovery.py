from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import yaml

from insta_permit_crawler.config import Settings, get_credentials
from insta_permit_crawler.models import CatalogRunResult, RunStatus, SiteCatalog
from insta_permit_crawler.storage.artifacts import ArtifactStore
from insta_permit_crawler.storage.models import RunRecord, SiteRunRecord
from insta_permit_crawler.storage.sqlite import SQLiteStorage
from insta_permit_crawler.validation import validate_catalog
from insta_permit_crawler.workflows.registry import get_adapter


def load_site_catalog(path: str | Path) -> SiteCatalog:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return SiteCatalog.model_validate(data)


async def run_catalog(path: str | Path, settings: Settings) -> CatalogRunResult:
    catalog = load_site_catalog(path)
    errors = validate_catalog(catalog, settings)
    if errors:
        joined = "\n".join(errors)
        raise ValueError(f"Catalog validation failed:\n{joined}")
    sites = catalog.sites
    if settings.max_sites_per_run is not None:
        sites = sites[: settings.max_sites_per_run]

    started_at = datetime.now(UTC)
    run_id = started_at.strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8]
    storage = SQLiteStorage()
    artifacts = ArtifactStore()
    storage.init_db()
    artifacts.create_run_dir(run_id)
    storage.create_run(
        RunRecord(
            run_id=run_id,
            started_at=started_at.isoformat(),
            status=RunStatus.PARTIAL.value,
        )
    )

    results = []
    success_count = 0
    for site in sites:
        try:
            adapter = get_adapter(site.adapter)
            credentials = get_credentials(settings, site.slug)
            result = await adapter.run(site, settings, credentials, artifacts, run_id)
        except Exception as exc:
            result = _failed_site_result(site.slug, site.display_name, site.adapter, exc)
        results.append(result)
        if result.status != RunStatus.FAILED:
            success_count += 1
        elif settings.fail_fast:
            break

        api_artifact_path = None
        scrape_artifact_path = None
        browser_artifact_path = None

        if result.api and result.api.raw_payload is not None:
            api_artifact_path = artifacts.write_json_artifact(
                run_id, site.slug, "api", "response.json", result.api.raw_payload
            )

        if result.scrape and result.scrape.raw_html is not None:
            scrape_artifact_path = artifacts.write_text_artifact(
                run_id, site.slug, "scrape", "listing.html", result.scrape.raw_html
            )
        if result.normalized_records:
            storage.save_permit_records(run_id, site.slug, result.normalized_records)

        if result.browser and result.browser.screenshot_path:
            browser_artifact_path = result.browser.screenshot_path

        storage.save_site_run(
            SiteRunRecord(
                run_id=run_id,
                site_slug=site.slug,
                adapter=result.adapter,
                status=result.status.value,
                error_count=len(result.errors),
                api_artifact_path=api_artifact_path,
                scrape_artifact_path=scrape_artifact_path,
                browser_artifact_path=browser_artifact_path,
            )
        )

    final_status = RunStatus.SUCCESS
    if success_count == 0:
        final_status = RunStatus.FAILED
    elif any(result.status in {RunStatus.FAILED, RunStatus.PARTIAL} for result in results):
        final_status = RunStatus.PARTIAL

    finished_at = datetime.now(UTC)
    storage.complete_run(run_id, finished_at.isoformat(), final_status.value)
    catalog_result = CatalogRunResult(
        run_id=run_id,
        started_at=started_at,
        finished_at=finished_at,
        status=final_status,
        results=results,
    )
    artifacts.write_manifest(run_id, catalog_result.model_dump(mode="json"))
    return catalog_result


def _failed_site_result(site_slug: str, display_name: str, adapter: str, exc: Exception):
    from insta_permit_crawler.models import SiteRunResult

    return SiteRunResult(
        site=site_slug,
        display_name=display_name,
        status=RunStatus.FAILED,
        adapter=adapter,
        errors=[f"site: {exc}"],
    )
