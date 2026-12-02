"""Command-line interface for YouTube-to-MP3."""

from __future__ import annotations

import argparse
import sys

import yt_dlp

from dag_template_python.downloader import download_playlist_audio, run_interactive


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="youtube-to-mp3",
        description="Download a YouTube playlist and convert its audio to MP3.",
    )
    parser.add_argument("playlist_url", nargs="?", help="YouTube playlist URL")
    parser.add_argument("-o", "--output", default="downloads")
    parser.add_argument(
        "-q",
        "--quality",
        choices=("128", "192", "256", "320"),
        default="192",
    )
    return parser


def main() -> int:
    """Parse arguments and execute the downloader."""
    parser = build_parser()
    args = parser.parse_args()
    if args.playlist_url is None:
        return run_interactive()
    try:
        download_playlist_audio(args.playlist_url, args.output, quality=args.quality)
    except KeyboardInterrupt:
        print("\nInterrupted. Completed downloads have been kept.")
        return 130
    except (ValueError, yt_dlp.utils.DownloadError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
