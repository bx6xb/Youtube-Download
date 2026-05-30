import pytest
from pathlib import Path

from ydl.parser import DownloadEntry, ParseError, parse_line, parse_links_file


def test_url_only():
    entry = parse_line("https://youtu.be/abc123", 1)
    assert entry == DownloadEntry(1, "https://youtu.be/abc123", None, False)


def test_url_with_tag():
    entry = parse_line("https://youtu.be/abc123 music", 2)
    assert entry == DownloadEntry(2, "https://youtu.be/abc123", "music", False)


def test_url_with_mp3():
    entry = parse_line("https://youtu.be/abc123 mp3", 3)
    assert entry == DownloadEntry(3, "https://youtu.be/abc123", None, True)


def test_url_tag_mp3():
    entry = parse_line("https://youtu.be/abc123 memes mp3", 4)
    assert entry == DownloadEntry(4, "https://youtu.be/abc123", "memes", True)


def test_skip_comments_and_blank():
    entry = parse_line("# comment", 5)
    assert entry is None
    entry = parse_line("", 6)
    assert entry is None


def test_invalid_no_url():
    with pytest.raises(ParseError, match="expected a YouTube URL"):
        parse_line("music https://youtu.be/x", 7)


def test_parse_file(tmp_path: Path):
    links = tmp_path / "links.txt"
    links.write_text(
        "https://youtu.be/a\n\n# skip\nhttps://youtu.be/b sfx mp3\n",
        encoding="utf-8",
    )
    entries = parse_links_file(links)
    assert len(entries) == 2
    assert entries[1].tag == "sfx"
    assert entries[1].audio_only is True
