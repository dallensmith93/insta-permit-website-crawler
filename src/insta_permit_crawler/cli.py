import asyncio
import json
from pathlib import Path

import typer
from pydantic import ValidationError
from rich.console import Console

from insta_permit_crawler.automation.browser import PlaywrightSession
from insta_permit_crawler.clients.api import RestClient
from insta_permit_crawler.config import get_settings
from insta_permit_crawler.scraping.extractor import fetch_html, parse_listing_cards, records_to_table
from insta_permit_crawler.utils.logging import configure_logging
from insta_permit_crawler.validation import validate_catalog
from insta_permit_crawler.workflows.permit_discovery import load_site_catalog, run_catalog

app = typer.Typer(help="Permit automation CLI.")
console = Console()


@app.callback()
def main() -> None:
    configure_logging()


@app.command("api-get")
def api_get(path: str) -> None:
    async def _run() -> None:
        settings = get_settings()
        client = RestClient(settings)
        try:
            data = await client.get_json(path)
        finally:
            await client.aclose()
        console.print_json(json.dumps(data))

    asyncio.run(_run())


@app.command("scrape-url")
def scrape_url(url: str, card: str = "article", title: str = "h2", status: str = ".status") -> None:
    async def _run() -> None:
        settings = get_settings()
        html = await fetch_html(url, timeout=settings.default_timeout)
        rows = records_to_table(
            parse_listing_cards(html, source_url=url, selectors={"card": card, "title": title, "status": status})
        )
        console.print_json(json.dumps(rows))

    asyncio.run(_run())


@app.command("browser-run")
def browser_run(url: str, headed: bool = False) -> None:
    async def _run() -> None:
        settings = get_settings().model_copy(update={"headless": not headed})
        async with PlaywrightSession(settings) as session:
            page = await session.new_page()
            await page.goto(url)
            console.print({"title": await page.title(), "url": page.url})

    asyncio.run(_run())


@app.command("run-workflow")
def run_workflow(path: Path) -> None:
    async def _run() -> None:
        settings = get_settings()
        results = await run_catalog(path, settings)
        console.print_json(results.model_dump_json())

    asyncio.run(_run())


@app.command("validate-config")
def validate_config(path: Path) -> None:
    settings = get_settings()
    try:
        catalog = load_site_catalog(path)
    except ValidationError as exc:
        console.print(f"[red]Config validation failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    errors = validate_catalog(catalog, settings)
    if errors:
        for error in errors:
            console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1)

    console.print(
        {
            "sites": len(catalog.sites),
            "slugs": [site.slug for site in catalog.sites],
            "status": "valid",
        }
    )


if __name__ == "__main__":
    app()
