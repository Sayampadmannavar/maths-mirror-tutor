"""Image upload validation and text-parsing helpers."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from PIL import Image, UnidentifiedImageError

from src.config import ALLOWED_EXTENSIONS, ALLOWED_MIME_TYPES, MAX_IMAGE_BYTES
from src.schemas import TranscribedStep


@dataclass(frozen=True)
class ImageValidationResult:
    """Outcome of validating an uploaded image file."""

    is_valid: bool
    error_message: str = ""
    image_bytes: bytes = b""
    mime_type: str = ""
    width: int = 0
    height: int = 0


def validate_uploaded_image(
    filename: str,
    content_type: str | None,
    raw_bytes: bytes,
    max_bytes: int = MAX_IMAGE_BYTES,
) -> ImageValidationResult:
    """Validate file extension, MIME type, byte size, and actual image decodability."""
    if not raw_bytes:
        return ImageValidationResult(
            is_valid=False,
            error_message="The uploaded file is empty. Please choose a clear photo of your work.",
        )

    if len(raw_bytes) > max_bytes:
        limit_mb = max_bytes / (1024 * 1024)
        return ImageValidationResult(
            is_valid=False,
            error_message=f"Image is too large (max {limit_mb:.0f} MB). Please upload a smaller photo.",
        )

    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return ImageValidationResult(
            is_valid=False,
            error_message="Unsupported file format. Please upload a JPG, PNG, or WEBP image.",
        )

    if content_type and content_type.lower() not in ALLOWED_MIME_TYPES:
        return ImageValidationResult(
            is_valid=False,
            error_message="Invalid image MIME type. Please upload a standard JPG, PNG, or WEBP photo.",
        )

    try:
        with Image.open(BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(BytesIO(raw_bytes)) as img_reopened:
            width, height = img_reopened.size
            fmt = (img_reopened.format or "").upper()
    except (UnidentifiedImageError, OSError, ValueError):
        return ImageValidationResult(
            is_valid=False,
            error_message="We could not read that image file. It may be corrupted—please try another photo.",
        )

    if width < 60 or height < 60:
        return ImageValidationResult(
            is_valid=False,
            error_message="That image is too tiny to read handwriting. Please upload a clearer photo.",
        )

    format_to_mime = {
        "JPEG": "image/jpeg",
        "PNG": "image/png",
        "WEBP": "image/webp",
    }
    resolved_mime = format_to_mime.get(fmt)
    if not resolved_mime:
        return ImageValidationResult(
            is_valid=False,
            error_message="Unsupported image encoding. Please save the photo as JPG, PNG, or WEBP.",
        )

    return ImageValidationResult(
        is_valid=True,
        image_bytes=raw_bytes,
        mime_type=resolved_mime,
        width=width,
        height=height,
    )


def parse_edited_steps(multiline_text: str) -> list[TranscribedStep]:
    """Parse student-edited lines into clean, 1-based TranscribedStep objects."""
    lines = [line.strip() for line in multiline_text.splitlines() if line.strip()]
    steps: list[TranscribedStep] = []
    for idx, line in enumerate(lines, start=1):
        cleaned = line
        prefix = f"{idx}."
        alt_prefix = f"{idx})"
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix) :].strip()
        elif cleaned.startswith(alt_prefix):
            cleaned = cleaned[len(alt_prefix) :].strip()
        if cleaned:
            steps.append(
                TranscribedStep(
                    step_number=len(steps) + 1,
                    expression=cleaned,
                    uncertain=False,
                    uncertainty_note="",
                )
            )
    return steps