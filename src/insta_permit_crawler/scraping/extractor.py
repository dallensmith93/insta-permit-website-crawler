from typing import Iterable

import httpx
from bs4 import BeautifulSoup

from insta_permit_crawler.models import PermitRecord, ScrapeResult


async def fetch_html(
    url: str,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: int = 30,
) -> str:
    async with httpx.AsyncClient(timeout=timeout, headers=headers) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.text


def parse_listing_cards(
    html: str,
    source_url: str,
    selectors: dict[str, str],
) -> list[PermitRecord]:
    soup = BeautifulSoup(html, "html.parser")
    records: list[PermitRecord] = []
    card_selector = selectors.get("card", "article")
    title_selector = selectors.get("title", "h2")
    status_selector = selectors.get("status", ".status")

    for card in soup.select(card_selector):
        title_node = card.select_one(title_selector)
        if not title_node:
            continue

        status_node = card.select_one(status_selector)
        records.append(
            PermitRecord(
                title=title_node.get_text(strip=True),
                status=status_node.get_text(strip=True) if status_node else None,
                source_url=source_url,
            )
        )

    return records


def records_to_table(records: Iterable[PermitRecord]) -> list[dict[str, str | None]]:
    return [
        {
            "title": record.title,
            "status": record.status,
            "source_url": record.source_url,
        }
        for record in records
    ]


def build_scrape_result(html: str, source_url: str, selectors: dict[str, str]) -> ScrapeResult:
    return ScrapeResult(
        source_url=source_url,
        records=parse_listing_cards(html, source_url=source_url, selectors=selectors),
        raw_html=html,
    )
