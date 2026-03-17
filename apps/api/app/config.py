from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    db_path: Path
    upload_dir: Path
    artifact_dir: Path
    lmstudio_url: str
    lmstudio_model: str
    lmstudio_timeout_seconds: float
    embedded_text_threshold: int
    max_upload_size_bytes: int
    max_page_count: int
    cors_origin: str

    @classmethod
    def from_env(cls) -> "Settings":
        root = Path(__file__).resolve().parents[2]
        data_dir = Path(os.getenv("GOATOCR_DATA_DIR", root / "data")).resolve()
        return cls(
            data_dir=data_dir,
            db_path=Path(os.getenv("GOATOCR_DB_PATH", data_dir / "goatocr.sqlite")).resolve(),
            upload_dir=Path(os.getenv("GOATOCR_UPLOAD_DIR", data_dir / "uploads")).resolve(),
            artifact_dir=Path(os.getenv("GOATOCR_ARTIFACT_DIR", data_dir / "artifacts")).resolve(),
            lmstudio_url=os.getenv("GOATOCR_LMSTUDIO_URL", "http://127.0.0.1:1234"),
            lmstudio_model=os.getenv("GOATOCR_LMSTUDIO_MODEL", "glm-ocr"),
            lmstudio_timeout_seconds=float(os.getenv("GOATOCR_LMSTUDIO_TIMEOUT", "45")),
            embedded_text_threshold=int(os.getenv("GOATOCR_EMBEDDED_TEXT_THRESHOLD", "20")),
            max_upload_size_bytes=int(os.getenv("GOATOCR_MAX_UPLOAD_SIZE_BYTES", str(25 * 1024 * 1024))),
            max_page_count=int(os.getenv("GOATOCR_MAX_PAGE_COUNT", "100")),
            cors_origin=os.getenv("GOATOCR_CORS_ORIGIN", "http://localhost:3000"),
        )
