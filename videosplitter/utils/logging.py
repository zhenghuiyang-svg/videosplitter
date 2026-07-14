"""Centralized logging setup. Idempotent, file + console, colored on TTY."""

from __future__ import annotations

import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from typing import Final

_LOG_FORMAT: Final = "%(asctime)s %(levelname)-7s %(name)s | %(message)s"
_DATE_FORMAT: Final = "%H:%M:%S"


def setup_logging(level: str = "INFO", log_file: str | None = None) -> None:
    """Configure root logger. Safe to call multiple times."""
    root = logging.getLogger()
    root.setLevel(level.upper())

    root.handlers = [h for h in root.handlers if not getattr(h, "_vs_owned", False)]

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(formatter)
    console._vs_owned = True  # type: ignore[attr-defined]
    root.addHandler(console)

    if log_file:
        os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        file_handler._vs_owned = True  # type: ignore[attr-defined]
        root.addHandler(file_handler)

    for noisy in ("urllib3", "httpx", "PIL", "multipart"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Return a child logger of the root logger."""
    return logging.getLogger(name)
