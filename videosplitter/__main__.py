"""Entry point for `python -m videosplitter`."""

from __future__ import annotations

import sys

from videosplitter.app import main


if __name__ == "__main__":
    sys.exit(main())