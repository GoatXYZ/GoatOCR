from __future__ import annotations

import base64
from io import BytesIO
from typing import Protocol

import httpx
import pytesseract
from PIL import Image


class OCRClient(Protocol):
    def extract_text(self, image_png_bytes: bytes) -> str:
        ...


class LMStudioOCRClient:
    def __init__(self, base_url: str, timeout_seconds: float = 45, model: str = "glm-ocr") -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.model = model

    def extract_text(self, image_png_bytes: bytes) -> str:
        image_b64 = base64.b64encode(image_png_bytes).decode("ascii")
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Extract text from page images with high fidelity."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Return only extracted text. Preserve line breaks when possible."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_b64}"}},
                    ],
                },
            ],
            "temperature": 0,
        }
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.post(f"{self.base_url}/v1/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            text = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )
            if isinstance(text, list):
                text = " ".join(part.get("text", "") for part in text if isinstance(part, dict))
            return str(text or "").strip()


class TesseractOCRClient:
    def extract_text(self, image_png_bytes: bytes) -> str:
        image = Image.open(BytesIO(image_png_bytes))
        try:
            return pytesseract.image_to_string(image).strip()
        except pytesseract.TesseractNotFoundError as exc:
            raise RuntimeError("Tesseract is not installed or not on PATH") from exc
