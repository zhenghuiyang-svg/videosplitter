"""Convert between seconds and SMPTE-style HH:MM:SS.mmm timecodes."""

from __future__ import annotations

import re
from datetime import timedelta

_TC_RE = re.compile(r"^(?P<h>\d{1,2}):(?P<m>\d{2}):(?P<s>\d{2})(?:[.,](?P<ms>\d{1,6}))?$")


def seconds_to_timecode(seconds: float, *, always_ms: bool = True) -> str:
    """Convert seconds to ``HH:MM:SS.mmm`` (or ``HH:MM:SS`` if ``always_ms`` is False)."""
    if seconds < 0:
        raise ValueError(f"seconds must be >= 0, got {seconds}")
    td = timedelta(seconds=seconds)
    total_ms = int(round(td.total_seconds() * 1000))
    hours, rem_ms = divmod(total_ms, 3_600_000)
    minutes, rem_ms = divmod(rem_ms, 60_000)
    secs, ms = divmod(rem_ms, 1000)
    if always_ms:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{ms:03d}"
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def timecode_to_seconds(tc: str) -> float:
    """Parse a timecode string back to seconds."""
    m = _TC_RE.match(tc.strip())
    if not m:
        raise ValueError(f"invalid timecode: {tc!r}")
    h = int(m.group("h"))
    mi = int(m.group("m"))
    s = int(m.group("s"))
    ms_raw = m.group("ms")
    if ms_raw is None:
        ms = 0
    else:
        # Pad to milliseconds (3 digits) then interpret
        ms = int(ms_raw.ljust(3, "0")[:3])
    return h * 3600 + mi * 60 + s + ms / 1000.0
