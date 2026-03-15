import pytest

from insta_permit_crawler.automation.browser import PlaywrightSession
from insta_permit_crawler.config import Settings
from insta_permit_crawler.models import BrowserAction, BrowserConfig, BrowserStep


@pytest.mark.asyncio
async def test_browser_steps_fill_and_assert_text(tmp_path) -> None:
    html = """
    <html>
      <body>
        <form>
          <input id="name" />
          <button id="set" type="button" onclick="document.getElementById('output').textContent=document.getElementById('name').value">Set</button>
          <div id="output"></div>
        </form>
      </body>
    </html>
    """
    browser_config = BrowserConfig(
        start_url="https://example.com",
        default_timeout_ms=5000,
        steps=[
            BrowserStep(action=BrowserAction.GOTO, value="data:text/html," + html),
            BrowserStep(action=BrowserAction.FILL, selector="#name", value="Permit A"),
            BrowserStep(action=BrowserAction.CLICK, value="#set"),
            BrowserStep(action=BrowserAction.ASSERT_TEXT, selector="#output", text="Permit A"),
        ],
    )
    settings = Settings()

    async with PlaywrightSession(settings, browser_config) as session:
        page = await session.new_page()
        result = await session.run_steps(page, browser_config.steps)

    assert result.title == ""
    assert result.screenshot_path is None


@pytest.mark.asyncio
async def test_browser_failure_captures_screenshot(tmp_path) -> None:
    html = "<html><body><div id='present'>Hi</div></body></html>"
    screenshot_path = tmp_path / "failure.png"
    browser_config = BrowserConfig(
        start_url="https://example.com",
        capture_failure_screenshot=True,
        default_timeout_ms=1000,
        steps=[
            BrowserStep(action=BrowserAction.GOTO, value="data:text/html," + html),
            BrowserStep(action=BrowserAction.ASSERT_TEXT, selector="#present", text="Missing"),
        ],
    )
    settings = Settings()

    async with PlaywrightSession(settings, browser_config) as session:
        page = await session.new_page()
        result = await session.run_steps(
            page,
            browser_config.steps,
            failure_screenshot_path=str(screenshot_path),
        )

    assert result.screenshot_path == str(screenshot_path)
    assert screenshot_path.exists()
