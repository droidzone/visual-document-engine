"""Stage 3.6 — semantic validation of resolved RSM styles."""

from __future__ import annotations

import re
from typing import Any

from vde.diagnostics import Diagnostic
from vde.validators.style.schema import FONT_WEIGHTS

_PT_PATTERN = re.compile(r"^(-?\d+(?:\.\d+)?)pt$")


def validate_rsm_semantic(rsm: dict[str, Any]) -> list[Diagnostic]:
    """Validate resolved style values — never mutates RSM."""
    diagnostics: list[Diagnostic] = []
    if not isinstance(rsm, dict):
        return diagnostics

    entries = rsm.get("entries")
    if not isinstance(entries, list):
        return diagnostics

    sorted_entries = sorted(
        (e for e in entries if isinstance(e, dict) and isinstance(e.get("source_id"), str)),
        key=lambda e: str(e["source_id"]),
    )

    for entry in sorted_entries:
        source_id = entry["source_id"]
        resolved_style = entry.get("resolved_style")
        if not isinstance(resolved_style, dict):
            continue
        base = f"$.entries[?(@.source_id=='{source_id}')].resolved_style"
        diagnostics.extend(
            _validate_semantic_tree(
                resolved_style,
                base_path=base,
                source_id=source_id,
                path_prefix=(),
            )
        )

    return diagnostics


def _validate_semantic_tree(
    node: dict[str, Any],
    *,
    base_path: str,
    source_id: str,
    path_prefix: tuple[str, ...],
) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []

    for key in sorted(node.keys()):
        value = node[key]
        path_parts = path_prefix + (key,)
        path = base_path + "".join(f".{part}" for part in path_parts)

        if isinstance(value, dict):
            if _is_style_leaf(value):
                diagnostics.extend(
                    _validate_semantic_leaf(
                        value,
                        path=path,
                        source_id=source_id,
                        path_prefix=path_parts,
                    )
                )
            else:
                diagnostics.extend(
                    _validate_semantic_tree(
                        value,
                        base_path=base_path,
                        source_id=source_id,
                        path_prefix=path_parts,
                    )
                )

    return diagnostics


def _validate_semantic_leaf(
    leaf: dict[str, Any],
    *,
    path: str,
    source_id: str,
    path_prefix: tuple[str, ...],
) -> list[Diagnostic]:
    if "token" in leaf:
        return []

    literal = leaf.get("value")
    if literal is None:
        return []

    diagnostics: list[Diagnostic] = []

    if path_prefix[:1] == ("effects",) and path_prefix[1:2] == ("opacity",):
        diagnostics.extend(_validate_opacity(literal, path=path, source_id=source_id))

    if path_prefix[:1] == ("font",) and path_prefix[1:2] == ("size",):
        diagnostics.extend(_validate_font_size(literal, path=path, source_id=source_id))

    if path_prefix[:1] == ("font",) and path_prefix[1:2] == ("weight",):
        diagnostics.extend(_validate_font_weight(literal, path=path, source_id=source_id))

    return diagnostics


def _validate_opacity(value: Any, *, path: str, source_id: str) -> list[Diagnostic]:
    try:
        numeric = float(str(value))
    except (TypeError, ValueError):
        return [
            _diag(
                "STYLE_INVALID_VALUE",
                f"Opacity MUST be a number between 0 and 1, got '{value}'",
                path=path,
                source_id=source_id,
            )
        ]
    if numeric < 0 or numeric > 1:
        return [
            _diag(
                "STYLE_INVALID_VALUE",
                f"Opacity MUST be between 0 and 1, got '{value}'",
                path=path,
                source_id=source_id,
            )
        ]
    return []


def _validate_font_size(value: Any, *, path: str, source_id: str) -> list[Diagnostic]:
    text = str(value)
    match = _PT_PATTERN.match(text)
    if not match:
        return []
    numeric = float(match.group(1))
    if numeric <= 0:
        return [
            _diag(
                "STYLE_INVALID_VALUE",
                f"Font size MUST be positive, got '{value}'",
                path=path,
                source_id=source_id,
            )
        ]
    return []


def _validate_font_weight(value: Any, *, path: str, source_id: str) -> list[Diagnostic]:
    text = str(value)
    if text in FONT_WEIGHTS:
        return []
    if text.isdigit() and text in FONT_WEIGHTS:
        return []
    return [
        _diag(
            "STYLE_INVALID_VALUE",
            f"Invalid font weight '{value}'",
            path=path,
            source_id=source_id,
        )
    ]


def _is_style_leaf(obj: dict[str, Any]) -> bool:
    if not obj:
        return True
    return "value" in obj or "token" in obj


def _diag(code: str, message: str, *, path: str, source_id: str) -> Diagnostic:
    return Diagnostic(
        category="style",
        code=code,
        severity="error",
        message=message,
        location={
            "path": path,
            "pipeline_stage": "rsm",
            "validation_category": "semantic",
            "element_id": source_id,
            "source_id": source_id,
        },
    )
