"""Parse link list text files."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

URL_PATTERN = re.compile(r"^https?://", re.IGNORECASE)
MP3_FLAG = "mp3"


@dataclass(frozen=True)
class DownloadEntry:
    line_number: int
    url: str
    tag: str | None
    audio_only: bool


class ParseError(ValueError):
    """Raised when a links file line is invalid."""


def _is_url(token: str) -> bool:
    return bool(URL_PATTERN.match(token))


def parse_line(line: str, line_number: int) -> DownloadEntry | None:
    """
    Parse one line: URL [tag] [mp3]

    URL is required. Tag and mp3 flag are optional.
    """
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None

    parts = stripped.split()
    if not parts:
        return None

    if not _is_url(parts[0]):
        raise ParseError(
            f"Line {line_number}: expected a YouTube URL as the first token, got {parts[0]!r}"
        )

    url = parts[0]
    remainder = parts[1:]

    audio_only = False
    if remainder and remainder[-1].lower() == MP3_FLAG:
        audio_only = True
        remainder = remainder[:-1]

    tag: str | None = None
    if len(remainder) == 1:
        tag = remainder[0]
    elif len(remainder) > 1:
        raise ParseError(
            f"Line {line_number}: too many tokens after URL. Expected: URL [tag] [mp3]"
        )

    return DownloadEntry(
        line_number=line_number,
        url=url,
        tag=tag,
        audio_only=audio_only,
    )


def parse_links_file(path: Path) -> list[DownloadEntry]:
    """Read and parse all download entries from a text file."""
    if not path.is_file():
        raise FileNotFoundError(f"Links file not found: {path}")

    entries: list[DownloadEntry] = []
    text = path.read_text(encoding="utf-8")
    for index, line in enumerate(text.splitlines(), start=1):
        entry = parse_line(line, index)
        if entry is not None:
            entries.append(entry)

    if not entries:
        raise ParseError(f"No valid links found in {path}")

    return entries
