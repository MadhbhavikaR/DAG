# YouTube-to-MP3

A Python 3.12+ command-line utility that downloads audio from a YouTube playlist and converts it to MP3 using [yt-dlp](https://github.com/yt-dlp/yt-dlp) and FFmpeg.

## Features

- Download audio from YouTube and YouTube Music playlists.
- Convert extracted audio to MP3 at 128, 192, 256, or 320 kbps.
- Skip unavailable entries and resume partial downloads when supported.
- Display playlist metadata and download progress.
- Choose an output directory.
- Use interactive prompts or command-line arguments.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [FFmpeg](https://ffmpeg.org/download.html), available on your system PATH
- Git

Use this utility only for content you own, have permission to download, or are otherwise legally entitled to access. Respect YouTube's Terms of Service and applicable copyright law.

## Installation

```bash
git clone https://github.com/MadhbhavikaR/DAG.git
cd DAG
git switch YouTube-to-MP3
uv sync --all-groups
```

## Usage

Interactive mode:

```bash
uv run youtube-to-mp3
```

Direct URL:

```bash
uv run youtube-to-mp3 "https://www.youtube.com/playlist?list=PLAYLIST_ID"
```

Choose output and bitrate:

```bash
uv run youtube-to-mp3 "https://www.youtube.com/playlist?list=PLAYLIST_ID" --output ./music --quality 320
```

Default output is `downloads/`; default bitrate is 192 kbps.

## Development

```bash
uv sync --all-groups
uv run ruff format .
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest --cov --cov-report=term-missing
```

The branch follows the DAG Python template's `src/` package layout, strict mypy configuration, Ruff checks, pytest coverage gate, and reproducible `uv.lock` policy.

## Releases

A tag matching `YouTube-to-MP3_X.Y.Z` creates a GitHub Release with generated release notes. Use a stable semantic version with three numeric components, no leading zeroes except for zero itself, and no `v` prefix.

```bash
uv run pytest
git tag -a YouTube-to-MP3_1.0.0 -m "Release 1.0.0"
git push origin YouTube-to-MP3_1.0.0
```

The tag must point to the intended release commit. GitHub Actions requires contents write permission to publish the release.

## License

This project inherits the repository's MIT license.
