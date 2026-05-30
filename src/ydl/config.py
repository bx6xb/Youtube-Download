"""Load tag-to-folder mappings from .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values

DEFAULT_TAG = "DEFAULT"
ENV_FILENAME = ".env"


def find_env_file(start: Path | None = None) -> Path | None:
    """Search upward from start (or cwd) for a .env file."""
    current = (start or Path.cwd()).resolve()
    for directory in [current, *current.parents]:
        candidate = directory / ENV_FILENAME
        if candidate.is_file():
            return candidate
    return None


def load_tag_paths(env_path: Path | None = None) -> dict[str, Path]:
    """Return tag name -> absolute folder path from .env."""
    path = env_path or find_env_file()
    raw: dict[str, str | None] = dotenv_values(path) if path else {}

    tags: dict[str, Path] = {}
    for key, value in raw.items():
        if not key or value is None or not str(value).strip():
            continue
        tags[key.strip()] = Path(value.strip()).expanduser().resolve()

    if DEFAULT_TAG not in tags:
        tags[DEFAULT_TAG] = Path.home() / "Downloads"

    return tags


def resolve_output_dir(tag: str | None, tag_paths: dict[str, Path]) -> Path:
    """Pick output folder for a tag, falling back to DEFAULT."""
    if tag and tag in tag_paths:
        return tag_paths[tag]
    return tag_paths[DEFAULT_TAG]


def ensure_output_dirs(tag_paths: dict[str, Path]) -> None:
    """Create all configured output directories."""
    seen: set[Path] = set()
    for folder in tag_paths.values():
        if folder in seen:
            continue
        seen.add(folder)
        folder.mkdir(parents=True, exist_ok=True)
