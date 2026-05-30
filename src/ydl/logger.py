"""Console logging helpers."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field


@dataclass
class DownloadResult:
    index: int
    total: int
    url: str
    title: str | None
    output_path: str | None
    success: bool
    error: str | None = None


@dataclass
class RunSummary:
    results: list[DownloadResult] = field(default_factory=list)

    @property
    def succeeded(self) -> int:
        return sum(1 for r in self.results if r.success)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if not r.success)


class ConsoleLogger:
    def info(self, message: str) -> None:
        print(message, file=sys.stdout)

    def error(self, message: str) -> None:
        print(message, file=sys.stderr)

    def progress(self, message: str) -> None:
        print(f"\r{message}", end="", file=sys.stdout, flush=True)

    def progress_done(self) -> None:
        print(file=sys.stdout)

    def print_header(self, total: int, links_file: str) -> None:
        self.info("")
        self.info("=" * 60)
        self.info(f"  ydl — YouTube batch downloader")
        self.info(f"  Links file: {links_file}")
        self.info(f"  Total links: {total}")
        self.info("=" * 60)
        self.info("")

    def print_item_start(
        self,
        index: int,
        total: int,
        url: str,
        tag: str | None,
        audio_only: bool,
        output_dir: str,
    ) -> None:
        mode = "audio (mp3)" if audio_only else "video (best quality)"
        tag_label = tag if tag else "DEFAULT"
        self.info(f"[{index}/{total}] Downloading")
        self.info(f"  URL:   {url}")
        self.info(f"  Tag:   {tag_label}")
        self.info(f"  Mode:  {mode}")
        self.info(f"  Save:  {output_dir}")

    def print_item_success(self, index: int, total: int, title: str, path: str) -> None:
        self.info(f"[{index}/{total}] Done — {title}")
        self.info(f"  Saved: {path}")
        self.info("")

    def print_item_failure(self, index: int, total: int, url: str, reason: str) -> None:
        self.error(f"[{index}/{total}] Failed — {url}")
        self.error(f"  Reason: {reason}")
        self.info("")

    def print_summary(self, summary: RunSummary) -> None:
        total = len(summary.results)
        self.info("=" * 60)
        self.info("  Summary")
        self.info("=" * 60)
        self.info(f"  Total:     {total}")
        self.info(f"  Succeeded: {summary.succeeded}")
        self.info(f"  Failed:    {summary.failed}")

        if summary.failed:
            self.info("")
            self.info("  Failed links:")
            for result in summary.results:
                if not result.success:
                    self.info(f"    [{result.index}] {result.url}")
                    if result.error:
                        self.info(f"        {result.error}")

        self.info("")
        if summary.failed == 0:
            self.info(f"  All {total} link(s) downloaded successfully.")
        else:
            self.info(f"  {summary.succeeded} of {total} link(s) downloaded successfully.")
        self.info("")
