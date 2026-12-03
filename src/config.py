"""Application configuration and safe environment loading."""

from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv(override=False)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_IMAGE_BYTES = 8 * 1024 * 1024  # 8 MB
ALLOWED_MIME_TYPES = frozenset({"image/jpeg", "image/png", "image/webp"})
ALLOWED_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp"})


@dataclass(frozen=True)
class AppConfig:
    """Immutable runtime configuration without leaking secrets in repr."""

    gemini_api_key: str | None
    gemini_model: str

    @property
    def has_api_key(self) -> bool:
        return bool(self.gemini_api_key and self.gemini_api_key.strip())

    def __repr__(self) -> str:
        masked = "***" if self.has_api_key else "None"
        return f"AppConfig(gemini_api_key={masked}, gemini_model={self.gemini_model!r})"


def _read_streamlit_secret(key: str) -> str | None:
    """Safely check Streamlit secrets if running inside Streamlit."""
    try:
        import streamlit as st

        if key in st.secrets:
            val = st.secrets[key]
            return str(val).strip() if val else None
    except Exception:
        return None
    return None


def load_config() -> AppConfig:
    """Load configuration from environment variables or Streamlit secrets."""
    api_key = os.getenv("GEMINI_API_KEY") or _read_streamlit_secret("GEMINI_API_KEY")
    if api_key:
        api_key = api_key.strip()
        if api_key in {"your_gemini_api_key_here", "PLACEHOLDER", ""}:
            api_key = None

    model = (
        os.getenv("GEMINI_MODEL")
        or _read_streamlit_secret("GEMINI_MODEL")
        or DEFAULT_MODEL
    ).strip()

    return AppConfig(gemini_api_key=api_key, gemini_model=model or DEFAULT_MODEL)