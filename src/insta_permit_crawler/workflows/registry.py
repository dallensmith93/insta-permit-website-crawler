from insta_permit_crawler.workflows.adapters.api_listing import ApiListingAdapter
from insta_permit_crawler.workflows.adapters.base import PortalAdapter
from insta_permit_crawler.workflows.adapters.browser_listing import BrowserListingAdapter
from insta_permit_crawler.workflows.adapters.public_listing import PublicListingAdapter


ADAPTERS: dict[str, type[PortalAdapter]] = {
    ApiListingAdapter.name: ApiListingAdapter,
    BrowserListingAdapter.name: BrowserListingAdapter,
    PublicListingAdapter.name: PublicListingAdapter,
}


def get_adapter(name: str) -> PortalAdapter:
    try:
        return ADAPTERS[name]()
    except KeyError as exc:
        available = ", ".join(sorted(ADAPTERS))
        raise ValueError(f"Unknown adapter '{name}'. Available adapters: {available}") from exc
