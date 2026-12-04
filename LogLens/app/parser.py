"""Parse common application log formats into structured records."""
from __future__ import annotations
import re
from datetime import datetime
from typing import Iterable
PATTERNS = [
    re.compile(
        r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?)"
        r"\s+(?:-\s*)?(?P<logger>[\w.\-]+)?\s*(?:-\s*)?"
        r"(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL)\s*(?:-\s*)?(?P<message>.*)$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(?P<timestamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)"
        r"\s+(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL)"
        r"\s+(?:\[(?P<logger>[^\]]+)\]\s*)?(?P<message>.*)$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL)\s*[:\-]\s*(?P<message>.*)$",
        re.IGNORECASE,
    ),
]
LEVEL_MAP = {"WARN": "WARNING"}
def parse_line(line: str, line_number: int) -> dict:
    raw = line.rstrip("\r\n")
    if not raw.strip():
        return {"line_number": line_number, "timestamp": None, "level": "UNPARSED",
                "logger": "", "message": "", "raw": raw, "parsed": False}
    for pattern in PATTERNS:
        match = pattern.match(raw.strip())
        if not match:
            continue
        values = match.groupdict()
        level = (values.get("level") or "INFO").upper()
        level = LEVEL_MAP.get(level, level)
        timestamp_text = values.get("timestamp")
        timestamp = None
        if timestamp_text:
            normalized = timestamp_text.replace(",", ".").replace("Z", "")
            for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S",
                        "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
                try:
                    timestamp = datetime.strptime(normalized, fmt)
                    break
                except ValueError:
                    pass
        return {"line_number": line_number, "timestamp": timestamp, "level": level,
                "logger": values.get("logger") or "", "message": values.get("message") or "",
                "raw": raw, "parsed": True}
    return {"line_number": line_number, "timestamp": None, "level": "UNPARSED",
            "logger": "", "message": raw, "raw": raw, "parsed": False}
def parse_text(text: str) -> list[dict]:
    return [parse_line(line, i) for i, line in enumerate(text.splitlines(), start=1)]
