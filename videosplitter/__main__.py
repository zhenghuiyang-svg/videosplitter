"""Entry point for `python -m videosplitter`."""

from __future__ import annotations

import sys

from videosplitter import __version__


def main() -> int:
    """Print version and exit. TUI launch happens via app.main in Task 8."""
    print(f"VideoSplitter {__version__}")
    return 0


if __name__ == "__main__":
    sys.exit(main())