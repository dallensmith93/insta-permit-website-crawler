from pathlib import Path

import pytest

from insta_permit_crawler.config import Settings
from insta_permit_crawler.models import RunStatus
from insta_permit_crawler.workflows.permit_discovery import run_catalog


@pytest.mark.asyncio
async def test_run_catalog_honors_max_sites_per_run() -> None:
    settings = Settings(max_sites_per_run=1)

    result = await run_catalog(Path("config/sites.example.yaml"), settings)

    assert result.status in {RunStatus.SUCCESS, RunStatus.PARTIAL, RunStatus.FAILED}
    assert len(result.results) == 1
