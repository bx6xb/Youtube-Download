"""Command-line interface for ydl."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ydl import __version__
from ydl.config import (
    DEFAULT_TAG,
    ensure_output_dirs,
    find_env_file,
    load_tag_paths,
    resolve_output_dir,
)
from ydl.downloader import Downloader
from ydl.logger import ConsoleLogger, DownloadResult, RunSummary
from ydl.parser import DownloadEntry, ParseError, parse_links_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ydl",
        description="Batch-download YouTube links from a text file with optional tags and mp3 mode.",
    )
    parser.add_argument(
        "links_file",
        type=Path,
        help="Path to a text file with links (format: URL [tag] [mp3])",
    )
    parser.add_argument(
        "--env",
        type=Path,
        default=None,
        help="Path to .env file with tag folder mappings (default: search upward from links file)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"ydl {__version__}",
    )
    return parser


def _resolve_env_path(links_file: Path, env_arg: Path | None) -> Path | None:
    if env_arg is not None:
        return env_arg.resolve()
    return find_env_file(links_file.parent)


def run_downloads(
    entries: list[DownloadEntry],
    tag_paths: dict[str, Path],
    logger: ConsoleLogger,
) -> RunSummary:
    ensure_output_dirs(tag_paths)
    downloader = Downloader(logger=logger)
    summary = RunSummary()
    total = len(entries)

    for index, entry in enumerate(entries, start=1):
        output_dir = resolve_output_dir(entry.tag, tag_paths)

        if entry.tag and entry.tag not in tag_paths:
            logger.error(
                f"[{index}/{total}] Warning: tag {entry.tag!r} not found in .env — using {DEFAULT_TAG}"
            )

        logger.print_item_start(
            index=index,
            total=total,
            url=entry.url,
            tag=entry.tag,
            audio_only=entry.audio_only,
            output_dir=str(output_dir),
        )

        try:
            title, filepath = downloader.download(
                url=entry.url,
                output_dir=output_dir,
                audio_only=entry.audio_only,
                index=index,
                total=total,
            )
            logger.print_item_success(index, total, title, filepath)
            summary.results.append(
                DownloadResult(
                    index=index,
                    total=total,
                    url=entry.url,
                    title=title,
                    output_path=filepath,
                    success=True,
                )
            )
        except Exception as exc:
            reason = str(exc).strip() or type(exc).__name__
            logger.print_item_failure(index, total, entry.url, reason)
            summary.results.append(
                DownloadResult(
                    index=index,
                    total=total,
                    url=entry.url,
                    title=None,
                    output_path=None,
                    success=False,
                    error=reason,
                )
            )

    return summary


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logger = ConsoleLogger()

    links_file: Path = args.links_file.resolve()
    env_path = _resolve_env_path(links_file, args.env)

    try:
        entries = parse_links_file(links_file)
    except FileNotFoundError as exc:
        logger.error(f"Error: {exc}")
        return 1
    except ParseError as exc:
        logger.error(f"Error: {exc}")
        return 1

    tag_paths = load_tag_paths(env_path)
    logger.print_header(len(entries), str(links_file))

    if env_path:
        logger.info(f"  Config: {env_path}")
    else:
        logger.info(f"  Config: no .env found — using default folder ({tag_paths[DEFAULT_TAG]})")
    logger.info("")

    summary = run_downloads(entries, tag_paths, logger)
    logger.print_summary(summary)

    return 0 if summary.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
