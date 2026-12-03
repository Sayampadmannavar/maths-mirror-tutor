"""Unit tests for file upload validation, schema parsing, and secret safety."""

from __future__ import annotations

from io import BytesIO
from PIL import Image
from pydantic import ValidationError
import pytest

from src.config import AppConfig
from src.schemas import TranscriptionResult, WobbleAnalysis
from src.validation import parse_edited_steps, validate_uploaded_image


def _make_png_bytes(width: int = 240, height: int = 160) -> bytes:
    buf = BytesIO()
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_valid_png_upload_passes() -> None:
    png_bytes = _make_png_bytes()
    result = validate_uploaded_image("attempt.png", "image/png", png_bytes)
    assert result.is_valid is True
    assert result.mime_type == "image/png"
    assert result.width == 240
    assert result.height == 160


def test_rejects_unsupported_extension() -> None:
    png_bytes = _make_png_bytes()
    result = validate_uploaded_image("notes.pdf", "application/pdf", png_bytes)
    assert result.is_valid is False
    assert "Unsupported file format" in result.error_message


def test_rejects_oversized_file() -> None:
    png_bytes = _make_png_bytes()
    result = validate_uploaded_image("big.png", "image/png", png_bytes, max_bytes=50)
    assert result.is_valid is False
    assert "too large" in result.error_message


def test_rejects_corrupted_bytes_with_valid_extension() -> None:
    result = validate_uploaded_image("fake.jpg", "image/jpeg", b"not-a-real-image")
    assert result.is_valid is False
    assert "could not read" in result.error_message


def test_structured_schema_rejects_malformed_wobble() -> None:
    with pytest.raises(ValidationError):
        WobbleAnalysis.model_validate_json('{"status": "unknown_status"}')


def test_transcription_detects_uncertain_step() -> None:
    payload = {
        "question_text": "Solve 3x - 5 = 10",
        "question_uncertain": False,
        "steps": [
            {"step_number": 1, "expression": "3x - 5 = 10", "uncertain": False},
            {
                "step_number": 2,
                "expression": "3x = 15?",
                "uncertain": True,
                "uncertainty_note": "Last digit could be 5 or 6",
            },
        ],
    }
    parsed = TranscriptionResult.model_validate(payload)
    assert parsed.has_uncertain_items is True


def test_parse_edited_steps_strips_numbering() -> None:
    raw = "1. 2(x + 3) = 14\n2) 2x + 6 = 14\n3. 2x = 8"
    steps = parse_edited_steps(raw)
    assert [s.expression for s in steps] == ["2(x + 3) = 14", "2x + 6 = 14", "2x = 8"]
    assert [s.step_number for s in steps] == [1, 2, 3]


def test_app_config_never_exposes_key_in_repr() -> None:
    cfg = AppConfig(gemini_api_key="AIzaSySuperSecretKey123", gemini_model="gemini-2.5-flash")
    assert "AIzaSySuperSecretKey123" not in repr(cfg)
    assert cfg.has_api_key is True