from insta_permit_crawler.config import Settings, get_credentials
from insta_permit_crawler.models import AuthMode, SiteCatalog, SiteDefinition
from insta_permit_crawler.workflows.registry import ADAPTERS


def validate_catalog(catalog: SiteCatalog, settings: Settings) -> list[str]:
    errors: list[str] = []
    seen_slugs: set[str] = set()

    for site in catalog.sites:
        errors.extend(_validate_site(site, settings, seen_slugs))

    return errors


def _validate_site(site: SiteDefinition, settings: Settings, seen_slugs: set[str]) -> list[str]:
    errors: list[str] = []

    if site.slug in seen_slugs:
        errors.append(f"{site.slug}: duplicate site slug")
    seen_slugs.add(site.slug)

    if site.adapter not in ADAPTERS:
        errors.append(f"{site.slug}: unknown adapter '{site.adapter}'")

    if site.browser and site.browser.steps and not site.browser.start_url:
        errors.append(f"{site.slug}: browser.start_url is required when browser steps are configured")

    required_scrape_selectors = {"card", "title"}
    missing_selectors = required_scrape_selectors - set(site.scrape.selectors)
    if missing_selectors:
        errors.append(
            f"{site.slug}: scrape selectors missing required keys {sorted(missing_selectors)}"
        )

    credentials = get_credentials(settings, site.slug)
    if site.auth_mode == AuthMode.API_TOKEN:
        has_token_reference = bool(site.credentials.api_token_env or credentials and credentials.api_token)
        if not has_token_reference:
            errors.append(f"{site.slug}: auth_mode api_token requires an API token mapping")

    if site.auth_mode in {AuthMode.BASIC, AuthMode.FORM}:
        has_user = bool(site.credentials.username_env or credentials and credentials.username)
        has_password = bool(site.credentials.password_env or credentials and credentials.password)
        if not (has_user and has_password):
            errors.append(f"{site.slug}: auth_mode {site.auth_mode.value} requires username/password")

    return errors
