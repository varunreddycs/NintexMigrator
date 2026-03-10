"""Utility helpers for filesystem and serialization."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any


def ensure_directory(path: Path) -> Path:
    """Create directory if missing and return the path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def sanitize_action_name(value: str, fallback: str = "action") -> str:
    """Turn free-form action names into deterministic safe keys for JSON objects."""
    cleaned = re.sub(r"[^0-9A-Za-z_]+", "_", value.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    if not cleaned:
        cleaned = fallback
    if cleaned[0].isdigit():
        cleaned = f"a_{cleaned}"
    return cleaned


def to_plain_data(value: Any) -> Any:
    """Convert dataclasses recursively into primitive Python types."""
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [to_plain_data(item) for item in value]
    if isinstance(value, dict):
        return {k: to_plain_data(v) for k, v in value.items()}
    return value


def write_json_file(path: Path, payload: Any) -> Path:
    """Write JSON using UTF-8 and stable pretty printing."""
    path.write_text(
        json.dumps(to_plain_data(payload), indent=2, ensure_ascii=False, sort_keys=True),
        encoding="utf-8",
    )
    return path


def percentage(part: int, whole: int) -> float:
    """Return a rounded percentage with zero-safe division."""
    if whole <= 0:
        return 0.0
    return round((part / whole) * 100.0, 2)
