from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from insta_permit_crawler.config import Settings


class RestClient:
    def __init__(
        self,
        settings: Settings,
        extra_headers: dict[str, str] | None = None,
        cookies: dict[str, str] | None = None,
    ) -> None:
        headers = {"User-Agent": settings.user_agent}
        if settings.api_token:
            headers["Authorization"] = f"Bearer {settings.api_token}"
        if extra_headers:
            headers.update(extra_headers)

        self._client = httpx.AsyncClient(
            base_url=settings.api_base_url,
            timeout=settings.default_timeout,
            headers=headers,
            cookies=cookies,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(3),
        wait=wait_fixed(1),
        reraise=True,
    )
    async def request_json(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        response = await self._client.request(method, path, params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    async def get_json(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        return await self.request_json("GET", path, params=params, headers=headers)

    async def get_text(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> str:
        response = await self._client.get(path, params=params, headers=headers)
        response.raise_for_status()
        return response.text
