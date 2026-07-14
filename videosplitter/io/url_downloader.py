"""Download a video from an HTTP(S) URL or a YouTube URL."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Callable

from videosplitter.utils.logging import get_logger

log = get_logger(__name__)

_YT_RE = re.compile(r"(youtube\.com|youtu\.be)")


class DownloadError(RuntimeError):
    """Raised when a download fails irrecoverably."""


def _is_youtube(url: str) -> bool:
    return bool(_YT_RE.search(url))


def download(
    url: str,
    dest_dir: str,
    *,
    progress: Callable[[int, int], None] | None = None,
) -> Path:
    """Download ``url`` into ``dest_dir`` and return the resulting file path.

    Uses yt-dlp if available for YouTube; otherwise falls back to plain HTTP GET
    via urllib.
    """
    Path(dest_dir).mkdir(parents=True, exist_ok=True)
    if _is_youtube(url):
        return _download_youtube(url, dest_dir, progress=progress)
    return _download_http(url, dest_dir, progress=progress)


def _download_http(
    url: str, dest_dir: str, *, progress: Callable[[int, int], None] | None
) -> Path:
    with tempfile.NamedTemporaryFile(delete=False, dir=dest_dir) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with urllib.request.urlopen(url) as resp:  # noqa: S310
            total = int(resp.headers.get("Content-Length", "0"))
            read = 0
            chunk = 64 * 1024
            with tmp_path.open("wb") as out:
                while True:
                    block = resp.read(chunk)
                    if not block:
                        break
                    out.write(block)
                    read += len(block)
                    if progress:
                        progress(read, total)
        name = Path(url).name or "download.bin"
        final = Path(dest_dir) / name
        if final.exists():
            final.unlink()
        shutil.move(str(tmp_path), str(final))
        return final
    except Exception as exc:
        if tmp_path.exists():
            tmp_path.unlink()
        raise DownloadError(f"HTTP download failed: {exc}") from exc


def _download_youtube(
    url: str, dest_dir: str, *, progress: Callable[[int, int], None] | None
) -> Path:
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        raise DownloadError(
            "yt-dlp is required for YouTube URLs. Install it with `pip install yt-dlp`."
        )
    out_template = str(Path(dest_dir) / "%(title)s.%(ext)s")
    cmd = [ytdlp, "--no-playlist", "-f", "best", "-o", out_template, url]
    log.info("running yt-dlp: %s", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)  # noqa: S603
    except subprocess.CalledProcessError as exc:
        raise DownloadError(f"yt-dlp failed: {exc.stderr}") from exc
    files = sorted(Path(dest_dir).iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        raise DownloadError("yt-dlp did not produce any file")
    return files[0]
