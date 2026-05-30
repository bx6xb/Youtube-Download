# ydl — YouTube Batch Downloader

A fast, local CLI tool for YouTubers who need to grab sounds, memes, and B-roll from YouTube without ad-filled websites. Point it at a text file of links; it downloads everything in the best available quality and sorts files into folders using simple tags.

---

## Table of Contents

- [Features](#features)
- [Install with Cursor or Other AI Agents](#install-with-cursor-or-other-ai-agents)
- [Manual Installation](#manual-installation)
- [Quick Start](#quick-start)
- [Links File Format](#links-file-format)
- [Tag Configuration (.env)](#tag-configuration-env)
- [Usage](#usage)
- [Console Output](#console-output)
- [Error Messages](#error-messages)
- [Requirements](#requirements)
- [Project Structure](#project-structure)
- [Development](#development)
- [License](#license)

---

## Features

- **Batch downloads** from a plain text file
- **Best quality** video + audio (merged MP4) by default
- **`mp3` flag** for audio-only extraction
- **Tags** route each link to a folder you define in `.env`
- **Progress logs** with `[1/10]` counters and download percentage
- **Summary** at the end: how many succeeded / failed, with reasons
- **Global command** `ydl` after install (persists across reboots on Windows)

---

## Install with Cursor or Other AI Agents

If you use **Cursor**, **Claude Code**, or another coding agent, you can skip manual setup. Clone or open this folder in the agent and paste something like:

> Install ydl globally on my machine. Run the Windows install script, make sure FFmpeg is available, copy `.env.example` to `.env`, and set `DEFAULT` to my Downloads folder.

The agent should:

1. Install Python dependencies (`pip install .` or `.\install.ps1` on Windows)
2. Confirm **FFmpeg** is on PATH (required for video merge and MP3)
3. Copy `.env.example` → `.env` and help you set folder paths
4. Run `ydl --version` to verify the global command

See [AGENTS.md](AGENTS.md) for agent-specific instructions.

---

## Manual Installation

### 1. Prerequisites

| Requirement | Notes |
|-------------|--------|
| **Python 3.10+** | [python.org](https://www.python.org/downloads/) — check **“Add Python to PATH”** on Windows |
| **FFmpeg** | [ffmpeg.org](https://ffmpeg.org/download.html) or `winget install FFmpeg` / `choco install ffmpeg` |

Verify:

```bash
python --version
ffmpeg -version
```

### 2. Install ydl globally

**Windows (recommended):**

```powershell
cd "C:\path\to\youtube-download"
.\install.ps1
```

This installs the package and adds Python’s `Scripts` folder to your **user PATH** so `ydl` works after reboot.

**macOS / Linux:**

```bash
cd /path/to/youtube-download
chmod +x install.sh
./install.sh
```

**Alternative (any OS, with [pipx](https://pipx.pypa.io/)):**

```bash
pipx install .
```

**Alternative (pip only):**

```bash
pip install .
```

Open a **new terminal** after install, then:

```bash
ydl --version
```

### 3. Configure folders

```bash
copy .env.example .env    # Windows
cp .env.example .env      # macOS/Linux
```

Edit `.env`:

```env
DEFAULT=C:\Users\You\Downloads
music=C:\Users\You\Videos\Music
memes=C:\Users\You\Videos\Memes
sfx=C:\Users\You\Videos\SFX
```

Left side = tag name (must match the tag in your links file).  
Right side = **absolute path** to the output folder.

---

## Quick Start

1. Create a links file (or copy `links.example.txt`):

```text
https://www.youtube.com/watch?v=VIDEO_ID
https://www.youtube.com/watch?v=OTHER_ID memes
https://www.youtube.com/watch?v=AUDIO_ID music mp3
```

2. Run:

```bash
ydl my-links.txt
```

Files are saved using the **YouTube video title** as the filename.

---

## Links File Format

One link per line:

```text
URL [tag] [mp3]
```

| Part | Required | Description |
|------|----------|-------------|
| `URL` | Yes | YouTube link (must be first) |
| `tag` | No | Folder tag defined in `.env` |
| `mp3` | No | Download audio only as MP3 |

- Lines starting with `#` are ignored.
- Empty lines are skipped.
- If `tag` is omitted, files go to the `DEFAULT` folder from `.env`.
- If `mp3` is omitted, full video is downloaded in best quality.

### Examples

```text
# Video → DEFAULT folder
https://www.youtube.com/watch?v=abc123

# Video → memes folder
https://www.youtube.com/watch?v=abc123 memes

# MP3 only → DEFAULT folder
https://www.youtube.com/watch?v=abc123 mp3

# MP3 only → music folder
https://www.youtube.com/watch?v=abc123 music mp3
```

---

## Tag Configuration (.env)

The tool looks for `.env` in:

1. Path passed with `--env`
2. Same directory as the links file, then parent folders up to the drive root

Example `.env`:

```env
DEFAULT=C:\Users\You\Downloads
music=C:\Users\You\Videos\Music
memes=C:\Users\You\Videos\Memes
```

If no `.env` is found, downloads go to `~/Downloads` (or `%USERPROFILE%\Downloads` on Windows).

Unknown tags fall back to `DEFAULT` with a warning.

---

## Usage

```bash
ydl <links-file> [--env PATH]
ydl --version
ydl --help
```

| Argument | Description |
|----------|-------------|
| `links-file` | Text file with YouTube URLs |
| `--env` | Optional path to `.env` (overrides auto-discovery) |

---

## Console Output

While running, you will see:

```text
============================================================
  ydl — YouTube batch downloader
  Links file: C:\links.txt
  Total links: 3
============================================================

[1/3] Downloading
  URL:   https://...
  Tag:   memes
  Mode:  video (best quality)
  Save:  C:\Users\You\Videos\Memes
  [1/3] Progress:  45.2% | Speed: 2.50MiB/s | ETA: 00:12
[1/3] Done — Video Title Here
  Saved: C:\Users\You\Videos\Memes\Video Title Here.mp4

...

============================================================
  Summary
============================================================
  Total:     3
  Succeeded: 2
  Failed:    1

  Failed links:
    [2] https://...
        Video is not available in your region.

  2 of 3 link(s) downloaded successfully.
```

Exit code: `0` if all succeeded, `1` if any failed.

---

## Error Messages

Common failures are translated to plain English, for example:

| Message | Likely cause |
|---------|----------------|
| Video is unavailable or was removed | Deleted or private/unlisted without access |
| Video is private | Owner restricted access |
| Age-restricted video | Needs signed-in cookies (not configured by default) |
| Video is not available in your region | Geo-block |
| Video blocked due to copyright | Content ID / takedown |
| FFmpeg is required but was not found | Install FFmpeg and add to PATH |
| URL is not a supported YouTube link | Invalid or non-YouTube URL |

Other errors show the first line of the underlying yt-dlp message.

---

## Requirements

- Python 3.10+
- FFmpeg (merge video+audio, extract MP3)
- Internet connection
- Dependencies: `yt-dlp`, `python-dotenv` (installed automatically)

---

## Project Structure

```
youtube-download/
├── src/ydl/           # Python package
├── tests/             # Unit tests
├── install.ps1        # Windows installer + PATH
├── install.sh         # Unix installer
├── .env.example       # Tag folder template
├── links.example.txt  # Example links file
├── AGENTS.md          # Instructions for AI agents
└── README.md          # This file
```

---

## Development

```bash
pip install -e ".[dev]"
pytest
python -m ydl links.example.txt
```

---

## License

MIT
