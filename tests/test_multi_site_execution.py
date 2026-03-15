from datetime import UTC, datetime

from insta_permit_crawler.models import CatalogRunResult, RunStatus, SiteRunResult


def test_partial_success_status_when_one_site_fails() -> None:
    result = CatalogRunResult(
        run_id="run-1",
        started_at=datetime.now(UTC),
        status=RunStatus.PARTIAL,
        results=[
            SiteRunResult(
                site="ok-site",
                display_name="OK Site",
                status=RunStatus.SUCCESS,
                adapter="api_listing",
            ),
            SiteRunResult(
                site="bad-site",
                display_name="Bad Site",
                status=RunStatus.FAILED,
                adapter="browser_listing",
                errors=["site: broken"],
            ),
        ],
    )

    assert result.status == RunStatus.PARTIAL
