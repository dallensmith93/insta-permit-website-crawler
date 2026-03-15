from collections.abc import Sequence

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

from insta_permit_crawler.config import Settings
from insta_permit_crawler.models import BrowserConfig, BrowserResult, BrowserStep


class PlaywrightSession:
    def __init__(self, settings: Settings, browser_config: BrowserConfig | None = None) -> None:
        self._settings = settings
        self._browser_config = browser_config
        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None

    async def __aenter__(self) -> "PlaywrightSession":
        self._playwright = await async_playwright().start()
        browser_launcher = getattr(self._playwright, self._settings.browser_channel)
        self._browser = await browser_launcher.launch(headless=self._settings.headless)
        context_kwargs = {}
        if self._browser_config and self._browser_config.storage_state_path:
            context_kwargs["storage_state"] = self._browser_config.storage_state_path
        self._context = await self._browser.new_context(**context_kwargs)
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def new_page(self) -> Page:
        if not self._context:
            raise RuntimeError("PlaywrightSession must be entered before opening pages.")
        page = await self._context.new_page()
        if self._browser_config:
            page.set_default_timeout(self._browser_config.default_timeout_ms)
        return page

    async def run_steps(
        self,
        page: Page,
        steps: Sequence[BrowserStep],
        failure_screenshot_path: str | None = None,
    ) -> BrowserResult:
        try:
            for step in steps:
                await self._run_step(page, step)
        except Exception as exc:
            error_message = str(exc)
            screenshot_path = None
            if failure_screenshot_path:
                await page.screenshot(path=failure_screenshot_path, full_page=True)
                screenshot_path = failure_screenshot_path
            return BrowserResult(
                final_url=page.url,
                title=await page.title(),
                screenshot_path=screenshot_path,
                error=error_message,
            )
        return BrowserResult(final_url=page.url, title=await page.title())

    async def _run_step(self, page: Page, step: BrowserStep) -> None:
        timeout = step.timeout_ms
        if step.action.value == "goto" and step.value:
            await page.goto(step.value, timeout=timeout)
        elif step.action.value == "wait_for_selector" and step.value:
            await page.wait_for_selector(step.value, timeout=timeout)
        elif step.action.value == "wait_for_load_state":
            await page.wait_for_load_state(step.state or "load", timeout=timeout)
        elif step.action.value == "wait_for_url" and step.value:
            await page.wait_for_url(step.value, timeout=timeout)
        elif step.action.value == "click" and step.value:
            await page.click(step.value, timeout=timeout)
        elif step.action.value == "fill" and step.selector and step.value:
            await page.fill(step.selector, step.value, timeout=timeout)
        elif step.action.value == "select_option" and step.selector and step.value:
            await page.select_option(step.selector, step.value, timeout=timeout)
        elif step.action.value == "press" and step.selector and step.value:
            await page.press(step.selector, step.value, timeout=timeout)
        elif step.action.value == "screenshot" and step.path:
            await page.screenshot(path=step.path, full_page=True)
        elif step.action.value == "assert_text" and step.selector and step.text:
            content = await page.text_content(step.selector, timeout=timeout)
            if content is None or step.text not in content:
                raise AssertionError(
                    f"Expected text '{step.text}' in selector '{step.selector}', got '{content}'"
                )
        else:
            raise ValueError(f"Unsupported browser step: {step.model_dump()}")
