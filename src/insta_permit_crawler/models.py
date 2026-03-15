from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl


class AuthMode(str, Enum):
    NONE = "none"
    API_TOKEN = "api_token"
    BASIC = "basic"
    FORM = "form"


class BrowserAction(str, Enum):
    GOTO = "goto"
    WAIT_FOR_SELECTOR = "wait_for_selector"
    WAIT_FOR_LOAD_STATE = "wait_for_load_state"
    WAIT_FOR_URL = "wait_for_url"
    CLICK = "click"
    FILL = "fill"
    SELECT_OPTION = "select_option"
    PRESS = "press"
    SCREENSHOT = "screenshot"
    ASSERT_TEXT = "assert_text"


class RunStatus(str, Enum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


class PermitRecord(BaseModel):
    title: str
    status: str | None = None
    source_url: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class NormalizedPermitRecord(BaseModel):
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
    source_portal: str
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class BrowserStep(BaseModel):
    action: BrowserAction
    value: str | None = None
    selector: str | None = None
    text: str | None = None
    state: str | None = None
    path: str | None = None
    timeout_ms: int | None = None


class RetryPolicy(BaseModel):
    attempts: int = 3
    backoff_seconds: float = 1.0


class PaginationConfig(BaseModel):
    strategy: str = "none"
    max_pages: int = 1


class SiteCredentials(BaseModel):
    username_env: str | None = None
    password_env: str | None = None
    api_token_env: str | None = None


class ScrapeConfig(BaseModel):
    listing_url: HttpUrl
    selectors: dict[str, str] = Field(default_factory=dict)
    pagination: PaginationConfig = Field(default_factory=PaginationConfig)


class ApiConfig(BaseModel):
    base_url: HttpUrl
    listing_path: str
    headers: dict[str, str] = Field(default_factory=dict)


class BrowserConfig(BaseModel):
    start_url: HttpUrl
    steps: list[BrowserStep] = Field(default_factory=list)
    storage_state_path: str | None = None
    capture_failure_screenshot: bool = True
    default_timeout_ms: int = 30000


class NormalizationConfig(BaseModel):
    status_map: dict[str, str] = Field(default_factory=dict)
    field_map: dict[str, str] = Field(default_factory=dict)
    defaults: dict[str, str] = Field(default_factory=dict)


class SiteDefinition(BaseModel):
    slug: str
    display_name: str
    adapter: str = "public_listing"
    auth_mode: AuthMode = AuthMode.NONE
    headers: dict[str, str] = Field(default_factory=dict)
    retry_policy: RetryPolicy = Field(default_factory=RetryPolicy)
    credentials: SiteCredentials = Field(default_factory=SiteCredentials)
    api: ApiConfig | None = None
    scrape: ScrapeConfig
    browser: BrowserConfig | None = None
    normalization: NormalizationConfig = Field(default_factory=NormalizationConfig)


class SiteCatalog(BaseModel):
    default_headers: dict[str, str] = Field(default_factory=dict)
    sites: list[SiteDefinition] = Field(default_factory=list)


class ApiResult(BaseModel):
    endpoint: str
    payload: Any
    raw_payload: Any | None = None


class ScrapeResult(BaseModel):
    source_url: str
    records: list[PermitRecord] = Field(default_factory=list)
    raw_html: str | None = None


class BrowserResult(BaseModel):
    final_url: str
    title: str
    screenshot_path: str | None = None
    trace_path: str | None = None
    error: str | None = None


class SiteRunResult(BaseModel):
    site: str
    display_name: str
    status: RunStatus
    adapter: str
    api: ApiResult | None = None
    scrape: ScrapeResult | None = None
    browser: BrowserResult | None = None
    normalized_records: list[NormalizedPermitRecord] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class CatalogRunResult(BaseModel):
    run_id: str
    started_at: datetime
    finished_at: datetime | None = None
    status: RunStatus
    results: list[SiteRunResult] = Field(default_factory=list)
