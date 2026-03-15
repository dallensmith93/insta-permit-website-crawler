from abc import ABC, abstractmethod

from insta_permit_crawler.storage.artifacts import ArtifactStore
from insta_permit_crawler.config import ResolvedCredentials, Settings
from insta_permit_crawler.models import SiteDefinition, SiteRunResult


class PortalAdapter(ABC):
    name = "base"

    @abstractmethod
    async def run(
        self,
        site: SiteDefinition,
        settings: Settings,
        credentials: ResolvedCredentials | None = None,
        artifact_store: ArtifactStore | None = None,
        run_id: str | None = None,
    ) -> SiteRunResult:
        raise NotImplementedError
