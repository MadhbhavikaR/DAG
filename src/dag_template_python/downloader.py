"""Playlist download and conversion functionality."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yt_dlp


def print_progress(status: dict[str, Any]) -> None:
    """Render concise progress information from yt-dlp."""
    state = status.get("status")
    if state == "downloading":
        downloaded = status.get("downloaded_bytes", 0)
        total = status.get("total_bytes") or status.get("total_bytes_estimate")
        if total:
            percentage = min(downloaded / total * 100, 100)
            downloaded_mb = downloaded / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            speed = status.get("speed")
            speed_text = f"{speed / (1024 * 1024):.1f} MB/s" if speed else "-- MB/s"
            print(
                f"\rDownloading: {percentage:5.1f}% "
                f"({downloaded_mb:.1f}/{total_mb:.1f} MB) {speed_text}",
                end="",
                flush=True,
            )
        else:
            print(
                f"\rDownloading: {downloaded / (1024 * 1024):.1f} MB",
                end="",
                flush=True,
            )
    elif state == "finished":
        print("\nDownload complete; converting to MP3...")
    elif state == "error":
        print("\nDownload error reported by yt-dlp.")


def _looks_like_youtube_url(value: str) -> bool:
    """Return whether a URL targets a recognized YouTube host."""
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    return host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")


def download_playlist_audio(
    playlist_url: str,
    output_path: str | Path = "downloads",
    *,
    quality: str = "192",
) -> int:
    """Download a playlist and convert available entries to MP3.

    Args:
        playlist_url: YouTube playlist URL.
        output_path: Destination directory for MP3 files.
        quality: Target MP3 bitrate in kbps (128, 192, 256, or 320).

    Returns:
        Number of available playlist entries discovered.

    Raises:
        ValueError: If the URL or quality is invalid.
        yt_dlp.utils.DownloadError: If yt-dlp cannot process the playlist.
    """
    if not playlist_url.strip():
        raise ValueError("A playlist URL is required.")
    if quality not in {"128", "192", "256", "320"}:
        raise ValueError("Quality must be one of: 128, 192, 256, 320.")
    if not _looks_like_youtube_url(playlist_url):
        raise ValueError("Enter a valid YouTube or YouTube Music URL.")

    destination = Path(output_path).expanduser()
    destination.mkdir(parents=True, exist_ok=True)
    options: dict[str, Any] = {
        "format": "bestaudio/best",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality,
            }
        ],
        "outtmpl": str(destination / "%(playlist_index)03d - %(title)s.%(ext)s"),
        "ignoreerrors": True,
        "noplaylist": False,
        "retries": 10,
        "fragment_retries": 10,
        "socket_timeout": 30,
        "progress_hooks": [print_progress],
        "continuedl": True,
        "overwrites": False,
        "quiet": False,
        "no_warnings": False,
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        playlist = downloader.extract_info(playlist_url, download=False)
        if not playlist:
            raise yt_dlp.utils.DownloadError("Could not retrieve playlist information.")
        entries = playlist.get("entries") or []
        valid_entries = [entry for entry in entries if entry is not None]
        print(f"Playlist: {playlist.get('title') or 'Untitled'}")
        print(f"Available tracks: {len(valid_entries)}")
        print(f"Output directory: {destination.resolve()}")
        print(f"MP3 bitrate: {quality} kbps")
        downloader.download([playlist_url])

    mp3_files = list(destination.glob("*.mp3"))
    total_bytes = sum(file.stat().st_size for file in mp3_files)
    print(f"Finished. MP3 files in output directory: {len(mp3_files)}")
    print(f"Total MP3 size: {total_bytes / (1024 * 1024):.1f} MB")
    return len(valid_entries)


def run_interactive() -> int:
    """Run the interactive terminal prompts."""
    try:
        playlist_url = input("YouTube playlist URL: ").strip()
        output_path = input("Output directory [downloads]: ").strip() or "downloads"
        quality = input("MP3 bitrate [192] (128/192/256/320): ").strip() or "192"
        confirmation = input("Start downloading this playlist? [Y/n]: ").strip().lower()
        if confirmation == "n":
            print("Cancelled.")
            return 0
        download_playlist_audio(playlist_url, output_path, quality=quality)
    except KeyboardInterrupt:
        print("\nInterrupted. Any completed downloads have been kept.")
        return 130
    except (ValueError, yt_dlp.utils.DownloadError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
