"""Canonical JSON I/O per RFC-001 §12."""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Any


def load_json(path: Path | str) -> Any:
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text)


def write_json(path: Path | str, data: Any) -> None:
    Path(path).write_text(canonical_dumps(data) + "\n", encoding="utf-8")


def canonicalize(value: Any) -> Any:
    """Deep-copy with sorted object keys and NFC-normalized strings."""
    if isinstance(value, dict):
        return {key: canonicalize(value[key]) for key in sorted(value)}
    if isinstance(value, list):
        return [canonicalize(item) for item in value]
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    return value


class _CanonicalEncoder(json.JSONEncoder):
    def encode(self, o: Any) -> str:
        return super().encode(canonicalize(o))

    def iterencode(self, o: Any, _one_shot: bool = False) -> Any:
        return super().iterencode(canonicalize(o), _one_shot=_one_shot)


def _format_number(value: float) -> str:
    if value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    text = repr(value)
    if text.endswith(".0"):
        return text[:-2]
    return text


def canonical_dumps(data: Any) -> str:
    """Serialize to RFC-001 canonical JSON (no insignificant whitespace)."""
    normalized = canonicalize(data)
    return _dumps_compact(normalized)


def canonical_bytes(data: Any) -> bytes:
    return canonical_dumps(data).encode("utf-8")


def _dumps_compact(value: Any) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return _format_number(value)
    if isinstance(value, list):
        if not value:
            return "[]"
        return "[" + ",".join(_dumps_compact(item) for item in value) + "]"
    if isinstance(value, dict):
        if not value:
            return "{}"
        parts = []
        for key in sorted(value):
            parts.append(json.dumps(key, ensure_ascii=False) + ":" + _dumps_compact(value[key]))
        return "{" + ",".join(parts) + "}"
    raise TypeError(f"Unsupported JSON type: {type(value)!r}")
