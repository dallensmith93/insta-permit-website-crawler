from pydantic import BaseModel


class RunRecord(BaseModel):
    run_id: str
    started_at: str
    finished_at: str | None = None
    status: str


class SiteRunRecord(BaseModel):
    run_id: str
    site_slug: str
    adapter: str
    status: str
    error_count: int
    api_artifact_path: str | None = None
    scrape_artifact_path: str | None = None
    browser_artifact_path: str | None = None


class PermitRecordRow(BaseModel):
    run_id: str
    site_slug: str
    permit_id: str | None = None
    title: str
    permit_type: str | None = None
    status: str | None = None
    address: str | None = None
    jurisdiction: str | None = None
    filed_date: str | None = None
    issued_date: str | None = None
    updated_date: str | None = None
    source_url: str
    source_portal: str = ""
    metadata_json: str
