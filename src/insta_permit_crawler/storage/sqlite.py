import json
import sqlite3
from pathlib import Path

from insta_permit_crawler.models import NormalizedPermitRecord
from insta_permit_crawler.storage.models import PermitRecordRow, RunRecord, SiteRunRecord


class SQLiteStorage:
    def __init__(self, db_path: str | Path = "data/insta_permit.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    started_at TEXT NOT NULL,
                    finished_at TEXT,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS site_runs (
                    run_id TEXT NOT NULL,
                    site_slug TEXT NOT NULL,
                    adapter TEXT NOT NULL,
                    status TEXT NOT NULL,
                    error_count INTEGER NOT NULL,
                    api_artifact_path TEXT,
                    scrape_artifact_path TEXT,
                    browser_artifact_path TEXT,
                    PRIMARY KEY (run_id, site_slug)
                );

                CREATE TABLE IF NOT EXISTS permit_records (
                    run_id TEXT NOT NULL,
                    site_slug TEXT NOT NULL,
                    permit_id TEXT,
                    title TEXT NOT NULL,
                    permit_type TEXT,
                    status TEXT,
                    address TEXT,
                    jurisdiction TEXT,
                    filed_date TEXT,
                    issued_date TEXT,
                    updated_date TEXT,
                    source_url TEXT NOT NULL,
                    source_portal TEXT NOT NULL,
                    metadata_json TEXT NOT NULL
                );
                """
            )

    def create_run(self, record: RunRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO runs (run_id, started_at, finished_at, status) VALUES (?, ?, ?, ?)",
                (record.run_id, record.started_at, record.finished_at, record.status),
            )

    def complete_run(self, run_id: str, finished_at: str, status: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE runs SET finished_at = ?, status = ? WHERE run_id = ?",
                (finished_at, status, run_id),
            )

    def save_site_run(self, record: SiteRunRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO site_runs
                (run_id, site_slug, adapter, status, error_count, api_artifact_path, scrape_artifact_path, browser_artifact_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.run_id,
                    record.site_slug,
                    record.adapter,
                    record.status,
                    record.error_count,
                    record.api_artifact_path,
                    record.scrape_artifact_path,
                    record.browser_artifact_path,
                ),
            )

    def save_permit_records(
        self,
        run_id: str,
        site_slug: str,
        records: list[NormalizedPermitRecord],
    ) -> None:
        rows = [
            PermitRecordRow(
                run_id=run_id,
                site_slug=site_slug,
                permit_id=record.permit_id,
                title=record.title,
                permit_type=record.permit_type,
                status=record.status,
                address=record.address,
                jurisdiction=record.jurisdiction,
                filed_date=record.filed_date,
                issued_date=record.issued_date,
                updated_date=record.updated_date,
                source_url=record.source_url,
                source_portal=record.source_portal,
                metadata_json=json.dumps(record.raw_metadata),
            )
            for record in records
        ]
        if not rows:
            return
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO permit_records
                (run_id, site_slug, permit_id, title, permit_type, status, address, jurisdiction, filed_date, issued_date, updated_date, source_url, source_portal, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        row.run_id,
                        row.site_slug,
                        row.permit_id,
                        row.title,
                        row.permit_type,
                        row.status,
                        row.address,
                        row.jurisdiction,
                        row.filed_date,
                        row.issued_date,
                        row.updated_date,
                        row.source_url,
                        row.source_portal,
                        row.metadata_json,
                    )
                    for row in rows
                ],
            )

    def count_rows(self, table: str) -> int:
        with self._connect() as conn:
            cur = conn.execute(f"SELECT COUNT(*) FROM {table}")
            return int(cur.fetchone()[0])

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)
