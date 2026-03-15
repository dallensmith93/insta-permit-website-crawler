import json
from pathlib import Path
from typing import Any


class ArtifactStore:
    def __init__(self, base_dir: str | Path = "data/runs") -> None:
        self.base_dir = Path(base_dir)

    def create_run_dir(self, run_id: str) -> Path:
        run_dir = self.base_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        return run_dir

    def write_json_artifact(
        self,
        run_id: str,
        site_slug: str,
        category: str,
        name: str,
        payload: Any,
    ) -> str:
        artifact_path = self._artifact_path(run_id, site_slug, category, name)
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        artifact_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return artifact_path.as_posix()

    def write_text_artifact(
        self,
        run_id: str,
        site_slug: str,
        category: str,
        name: str,
        content: str,
    ) -> str:
        artifact_path = self._artifact_path(run_id, site_slug, category, name)
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        artifact_path.write_text(content, encoding="utf-8")
        return artifact_path.as_posix()

    def write_manifest(self, run_id: str, payload: Any) -> str:
        run_dir = self.create_run_dir(run_id)
        manifest_path = run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return manifest_path.as_posix()

    def browser_artifact_path(self, run_id: str, site_slug: str, name: str) -> str:
        artifact_path = self._artifact_path(run_id, site_slug, "browser", name)
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        return artifact_path.as_posix()

    def _artifact_path(self, run_id: str, site_slug: str, category: str, name: str) -> Path:
        return self.base_dir / run_id / site_slug / category / name
