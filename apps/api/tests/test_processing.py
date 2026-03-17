from __future__ import annotations

from dataclasses import dataclass

from app.processing import PageProcessor
from tests.conftest import StubOCRClient


@dataclass
class FakePixmap:
    def tobytes(self, _fmt: str) -> bytes:
        return b"fake-image"


@dataclass
class FakePage:
    number: int
    embedded_text: str

    def get_text(self, option: str = "text") -> str:  # noqa: ARG002
        return self.embedded_text

    def get_pixmap(self, dpi: int = 300) -> FakePixmap:  # noqa: ARG002
        return FakePixmap()


def test_uses_embedded_text_for_strong_pages() -> None:
    lm = StubOCRClient(responses=["should not be used"])
    tesseract = StubOCRClient(responses=["should not be used"])
    processor = PageProcessor(lm_client=lm, tesseract_client=tesseract, embedded_text_threshold=20)

    result = processor.extract(FakePage(number=0, embedded_text="This embedded text is definitely strong enough."))

    assert result.status == "succeeded"
    assert result.source == "embedded_text"
    assert lm.calls == 0
    assert tesseract.calls == 0


def test_uses_lmstudio_for_weak_embedded_text() -> None:
    lm = StubOCRClient(responses=["lm extracted"])
    tesseract = StubOCRClient(responses=["tesseract extracted"])
    processor = PageProcessor(lm_client=lm, tesseract_client=tesseract, embedded_text_threshold=20)

    result = processor.extract(FakePage(number=0, embedded_text="weak"))

    assert result.status == "succeeded"
    assert result.source == "glm_ocr"
    assert result.text == "lm extracted"
    assert lm.calls == 1
    assert tesseract.calls == 0


def test_falls_back_to_tesseract_when_lmstudio_fails() -> None:
    lm = StubOCRClient(errors=[RuntimeError("lm down")])
    tesseract = StubOCRClient(responses=["tesseract recovered"])
    processor = PageProcessor(lm_client=lm, tesseract_client=tesseract, embedded_text_threshold=20)

    result = processor.extract(FakePage(number=0, embedded_text="tiny"))

    assert result.status == "succeeded"
    assert result.source == "fallback_ocr"
    assert result.text == "tesseract recovered"
    assert lm.calls == 1
    assert tesseract.calls == 1
