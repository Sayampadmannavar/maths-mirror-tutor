"""Create a clean source archive at dist/maths-mirror-tutor.zip excluding secrets and caches."""

from __future__ import annotations

from pathlib import Path
import zipfile

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".streamlit",
    ".vscode",
    ".idea",
}

EXCLUDED_FILES = {
    ".env",
    "secrets.toml",
}

EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".log"}


def build_zip(project_root: Path | None = None) -> Path:
    root = (project_root or Path(__file__).resolve().parent.parent).resolve()
    dist_dir = root / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dist_dir / "maths-mirror-tutor.zip"

    with zipfile.ZipFile(zip_path, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if any(part in EXCLUDED_DIRS for part in rel.parts):
                continue
            if path.name in EXCLUDED_FILES or (
                path.name.startswith(".env.") and path.name != ".env.example"
            ):
                continue
            if path.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            archive.write(path, arcname=f"maths-mirror-tutor/{rel.as_posix()}")

    return zip_path


if __name__ == "__main__":
    output = build_zip()
    print(f"Created clean archive: {output}")