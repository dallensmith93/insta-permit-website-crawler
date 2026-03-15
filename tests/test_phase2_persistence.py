import sqlite3
from pathlib import Path

from insta_permit_crawler.models import (
    CatalogRunResult,
    NormalizedPermitRecord,
    PermitRecord,
    RunStatus,
    ScrapeResult,
    SiteRunResult,
)
from insta_permit_crawler.storage.artifacts import ArtifactStore
from insta_permit_crawler.storage.models import RunRecord, SiteRunRecord
from insta_permit_crawler.storage.sqlite import SQLiteStorage


def test_sqlite_storage_and_artifacts(tmp_path: Path) -> None:
    db_path = tmp_path / "insta_permit.db"
    runs_dir = tmp_path / "runs"

    storage = SQLiteStorage(db_path)
    artifacts = ArtifactStore(runs_dir)
    storage.init_db()

    storage.create_run(
        RunRecord(
            run_id="run-1",
            started_at="2026-03-15T00:00:00+00:00",
            status=RunStatus.PARTIAL.value,
        )
    )

    api_path = artifacts.write_json_artifact("run-1", "sample-city", "api", "response.json", {"ok": True})
    scrape_path = artifacts.write_text_artifact(
        "run-1", "sample-city", "scrape", "listing.html", "<html></html>"
    )

    storage.save_site_run(
        SiteRunRecord(
            run_id="run-1",
            site_slug="sample-city",
            adapter="public_listing",
            status=RunStatus.SUCCESS.value,
            error_count=0,
            api_artifact_path=api_path,
            scrape_artifact_path=scrape_path,
        )
    )
    storage.save_permit_records(
        "run-1",
        "sample-city",
        [
            NormalizedPermitRecord(
                permit_id="A-1",
                title="Permit A",
                permit_type="Building",
                status="Open",
                jurisdiction="Sample City",
                source_url="https://example.com/permits/1",
                source_portal="sample-city",
            )
        ],
    )
    storage.complete_run("run-1", "2026-03-15T00:01:00+00:00", RunStatus.SUCCESS.value)

    manifest = CatalogRunResult(
        run_id="run-1",
        started_at="2026-03-15T00:00:00+00:00",
        finished_at="2026-03-15T00:01:00+00:00",
        status=RunStatus.SUCCESS,
        results=[
            SiteRunResult(
                site="sample-city",
                display_name="Sample City",
                status=RunStatus.SUCCESS,
                adapter="public_listing",
                scrape=ScrapeResult(
                    source_url="https://example.com/permits",
                    records=[
                        PermitRecord(
                            title="Permit A",
                            status="Open",
                            source_url="https://example.com/permits/1",
                        )
                    ],
                    raw_html="<html></html>",
                ),
            )
        ],
    )
    manifest_path = artifacts.write_manifest("run-1", manifest.model_dump(mode="json"))

    assert Path(api_path).exists()
    assert Path(scrape_path).exists()
    assert Path(manifest_path).exists()
    assert storage.count_rows("runs") == 1
    assert storage.count_rows("site_runs") == 1
    assert storage.count_rows("permit_records") == 1

    conn = sqlite3.connect(db_path)
    try:
        status = conn.execute("SELECT status FROM runs WHERE run_id = 'run-1'").fetchone()[0]
    finally:
        conn.close()

    assert status == RunStatus.SUCCESS.value
