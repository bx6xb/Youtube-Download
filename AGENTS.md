# Agent Instructions — ydl

This file guides AI agents (Cursor, Claude Code, etc.) working on this repository.

## Project Overview

**ydl** is a CLI batch YouTube downloader. Users maintain a text file of links and run:

```bash
ydl path/to/links.txt
```

Each line: `URL [tag] [mp3]`. Tags route files to folders defined in `.env`.

## Repository Layout

```
src/ydl/
  cli.py         — argparse entry, orchestration
  parser.py      — links file parsing
  config.py      — .env tag → folder mapping
  downloader.py  — yt-dlp wrapper, progress hooks, error humanization
  logger.py      — console output and run summary
tests/           — pytest unit tests
install.ps1      — Windows global install + PATH
install.sh       — Unix install
.env.example     — tag folder template
links.example.txt
```

## When the User Asks to Install or Set Up

1. Ensure **Python 3.10+** and **FFmpeg** are installed and on PATH.
2. From project root:
   - **Windows:** `.\install.ps1`
   - **macOS/Linux:** `chmod +x install.sh && ./install.sh`
   - **Fallback:** `pip install .` or `pipx install .`
3. Copy `.env.example` → `.env` and set absolute paths for `DEFAULT` and any tags.
4. Verify: `ydl --version` and a test run with `links.example.txt`.

Do not skip FFmpeg — video merge and mp3 conversion require it.

## When the User Asks to Modify Behavior

| Feature | Location |
|---------|----------|
| Link line format | `parser.py` |
| Tag / DEFAULT folders | `config.py`, `.env.example` |
| Download quality / mp3 | `downloader.py` |
| Console logs / summary | `logger.py`, `cli.py` |
| CLI flags | `cli.py` |

After parser changes, update `tests/test_parser.py`, `links.example.txt`, and README.

## Quality Bar

- English-only user-facing text
- Failed downloads must show a human-readable reason
- Show `[n/total]` progress and percent during each download
- End with success/failure summary
- Do not commit `.env` with real paths (use `.env.example`)

## Common User Requests

- **Add a new tag:** document in README, add example line to `.env.example` and `links.example.txt`
- **Change default folder:** update `DEFAULT` handling in `config.py` if logic changes; otherwise `.env.example` only
- **Global command not found:** re-run `install.ps1` / ensure Python `Scripts` is on user PATH; open new terminal

## Testing

```bash
pip install -e ".[dev]"
pytest
```

Parser tests do not hit the network. Full download tests are manual.
