"""YouTube download logic via yt-dlp."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yt_dlp
from yt_dlp.utils import DownloadError, ExtractorError

from ydl.logger import ConsoleLogger


def _humanize_error(exc: BaseException) -> str:
    message = str(exc).strip()
    if not message:
        return type(exc).__name__

    lower = message.lower()

    patterns: list[tuple[str, str]] = [
        (r"video unavailable|this video is unavailable", "Video is unavailable or was removed."),
        (r"private video", "Video is private."),
        (r"sign in to confirm your age|age.restricted|age restricted", "Age-restricted video (may require cookies)."),
        (r"not available in your country|geo.?blocked|blocked it in your country", "Video is not available in your region."),
        (r"copyright|blocked.*copyright", "Video blocked due to copyright."),
        (r"live event.*ended|premiere", "Live stream or premiere is not available for download."),
        (r"members.only|join this channel", "Members-only content."),
        (r"playlist.*private", "Playlist or video is private."),
        (r"http error 403|403 forbidden", "Access denied (HTTP 403)."),
        (r"http error 404|404", "Video not found (HTTP 404)."),
        (r"unable to download|giving up after", "Network error while downloading."),
        (r"ffmpeg|ffprobe", "FFmpeg is required but was not found. Install FFmpeg and add it to PATH."),
        (r"unsupported url|no suitable extractor", "URL is not a supported YouTube link."),
    ]

    for pattern, friendly in patterns:
        if re.search(pattern, lower):
            return friendly

    first_line = message.splitlines()[0]
    if len(first_line) > 200:
        first_line = first_line[:197] + "..."
    return first_line


class Downloader:
    def __init__(self, logger: ConsoleLogger | None = None) -> None:
        self.logger = logger or ConsoleLogger()
        self._current_index = 0
        self._current_total = 0

    def _progress_hook(self, data: dict[str, Any]) -> None:
        if data.get("status") != "downloading":
            return

        percent = data.get("_percent_str", "").strip() or "0%"
        speed = data.get("_speed_str", "").strip() or "—"
        eta = data.get("_eta_str", "").strip() or "—"
        self.logger.progress(
            f"  [{self._current_index}/{self._current_total}] Progress: {percent} | Speed: {speed} | ETA: {eta}"
        )

    def download(
        self,
        url: str,
        output_dir: Path,
        audio_only: bool,
        index: int,
        total: int,
    ) -> tuple[str, str]:
        """
        Download one URL. Returns (title, output_file_path).
        Raises DownloadError or ExtractorError on failure.
        """
        self._current_index = index
        self._current_total = total

        output_dir.mkdir(parents=True, exist_ok=True)
        outtmpl = str(output_dir / "%(title)s.%(ext)s")

        ydl_opts: dict[str, Any] = {
            "outtmpl": outtmpl,
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [self._progress_hook],
            "retries": 3,
            "fragment_retries": 3,
        }

        if audio_only:
            ydl_opts.update(
                {
                    "format": "bestaudio/best",
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "320",
                        }
                    ],
                }
            )
        else:
            ydl_opts.update(
                {
                    "format": "bestvideo+bestaudio/best",
                    "merge_output_format": "mp4",
                }
            )

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info is None:
                    raise DownloadError("Could not extract video information.")

                title = info.get("title") or "Unknown title"
                filepath = ydl.prepare_filename(info)

                if audio_only:
                    filepath = str(Path(filepath).with_suffix(".mp3"))

                self.logger.progress_done()
                return title, filepath
        except (DownloadError, ExtractorError) as exc:
            self.logger.progress_done()
            raise DownloadError(_humanize_error(exc)) from exc
