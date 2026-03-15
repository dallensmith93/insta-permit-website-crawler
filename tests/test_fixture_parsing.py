from pathlib import Path

from insta_permit_crawler.scraping.extractor import parse_listing_cards


def test_fixture_html_parses_expected_records() -> None:
    html = Path("tests/fixtures/html/api_listing_sample.html").read_text(encoding="utf-8")

    records = parse_listing_cards(
        html,
        source_url="https://example.com/permits",
        selectors={"card": "article", "title": "h2", "status": ".status"},
    )

    assert len(records) == 2
    assert records[0].title == "Permit A"
    assert records[1].status == "Closed"
