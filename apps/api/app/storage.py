from __future__ import annotations

from pathlib import Path


class FileStorage:
    def __init__(self, upload_dir: Path, artifact_dir: Path) -> None:
        self.upload_dir = upload_dir
        self.artifact_dir = artifact_dir

    def init(self) -> None:
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.artifact_dir.mkdir(parents=True, exist_ok=True)

    def upload_path(self, job_id: str) -> Path:
        return self.upload_dir / f"{job_id}.pdf"

    def artifact_text_path(self, job_id: str) -> Path:
        return self.artifact_dir / f"{job_id}.txt"

