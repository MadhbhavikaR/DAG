"""Tests for the YouTube-to-MP3 CLI."""

from youtube_to_mp3.downloader import _looks_like_youtube_url


def test_youtube_url_is_recognized() -> None:
    """Recognize YouTube playlist URLs."""
    assert _looks_like_youtube_url("https://www.youtube.com/playlist?list=abc")


def test_unrelated_url_is_rejected() -> None:
    """Reject URLs outside YouTube domains."""
    assert not _looks_like_youtube_url("https://example.com")
