"""Tests for the YouTube-to-MP3 CLI and downloader."""

from pathlib import Path
from typing import Any

import pytest

from dag_template_python.downloader import (
    _looks_like_youtube_url,
    download_playlist_audio,
    print_progress,
)


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.youtube.com/playlist?list=abc", True),
        ("https://music.youtube.com/playlist?list=abc", True),
        ("https://youtu.be/abcdef", True),
        ("https://example.com/watch?v=abc", False),
        ("not a url", False),
    ],
)
def test_looks_like_youtube_url(url: str, expected: bool) -> None:
    """Recognize YouTube URLs and reject unrelated hosts."""
    assert _looks_like_youtube_url(url) is expected


@pytest.mark.parametrize("quality", ["128", "192", "256", "320"])
def test_download_accepts_supported_quality(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, quality: str
) -> None:
    """Accept the supported MP3 bitrates using a stub downloader."""

    class FakeYoutubeDL:
        def __init__(self, options: dict[str, Any]) -> None:
            self.options = options

        def __enter__(self) -> FakeYoutubeDL:
            return self

        def __exit__(self, *args: object) -> None:
            return None

        def extract_info(self, url: str, download: bool = False) -> dict[str, Any]:
            return {"title": "Example", "entries": [{"id": "1"}, None]}

        def download(self, urls: list[str]) -> None:
            return None

    monkeypatch.setattr("dag_template_python.downloader.yt_dlp.YoutubeDL", FakeYoutubeDL)
    assert download_playlist_audio(
        "https://www.youtube.com/playlist?list=abc", tmp_path, quality=quality
    ) == 1


@pytest.mark.parametrize(
    ("url", "quality", "message"),
    [
        ("", "192", "required"),
        ("https://example.com", "192", "YouTube"),
        ("https://youtube.com/playlist?list=x", "999", "Quality"),
    ],
)
def test_download_validates_inputs(
    tmp_path: Path, url: str, quality: str, message: str
) -> None:
    """Reject invalid URLs and bitrates before making requests."""
    with pytest.raises(ValueError, match=message):
        download_playlist_audio(url, tmp_path, quality=quality)


def test_print_progress_downloading(capsys: pytest.CaptureFixture[str]) -> None:
    """Display percent, size, and speed when total bytes are known."""
    print_progress(
        {
            "status": "downloading",
            "downloaded_bytes": 1024 * 1024,
            "total_bytes": 2 * 1024 * 1024,
            "speed": 1024 * 1024,
        }
    )
    assert "50.0%" in capsys.readouterr().out


def test_print_progress_without_total(capsys: pytest.CaptureFixture[str]) -> None:
    """Display downloaded size when total bytes are unavailable."""
    print_progress({"status": "downloading", "downloaded_bytes": 1024})
    assert "0.0 MB" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("state", "expected"),
    [("finished", "converting"), ("error", "error")],
)
def test_print_progress_states(
    capsys: pytest.CaptureFixture[str], state: str, expected: str
) -> None:
    """Report completion and error states."""
    print_progress({"status": state})
    assert expected in capsys.readouterr().out.lower()
