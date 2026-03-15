from functools import lru_cache

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ResolvedCredentials(BaseModel):
    username: str | None = None
    password: str | None = None
    api_token: str | None = None


class Settings(BaseSettings):
    permit_env: str = Field(default="local", alias="PERMIT_ENV")
    api_base_url: str = Field(default="https://api.example.com", alias="PERMIT_API_BASE_URL")
    api_token: str | None = Field(default=None, alias="PERMIT_API_TOKEN")
    user_agent: str = Field(default="insta-permit-crawler/0.1", alias="PERMIT_USER_AGENT")
    default_timeout: int = Field(default=30, alias="PERMIT_DEFAULT_TIMEOUT")
    headless: bool = Field(default=True, alias="PERMIT_HEADLESS")
    browser_channel: str = Field(default="chromium", alias="PERMIT_BROWSER_CHANNEL")
    username: str | None = Field(default=None, alias="PERMIT_USERNAME")
    password: str | None = Field(default=None, alias="PERMIT_PASSWORD")
    max_sites_per_run: int | None = Field(default=None, alias="PERMIT_MAX_SITES_PER_RUN")
    fail_fast: bool = Field(default=False, alias="PERMIT_FAIL_FAST")
    credentials_json: dict[str, ResolvedCredentials] = Field(
        default_factory=dict,
        alias="PERMIT_CREDENTIALS_JSON",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def get_credentials(settings: Settings, site_slug: str) -> ResolvedCredentials | None:
    return settings.credentials_json.get(site_slug)
