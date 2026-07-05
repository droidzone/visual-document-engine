"""Stage 3.6 — structural validation of the completed RSM."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic
from vde.validators.style.schema import FORBIDDEN_STYLE_KEYS, STYLE_SECTIONS


def validate_rsm_structural(rsm: dict[str, Any]) -> list[Diagnostic]:
    """
    Validate RSM shape and resolved_style structure.

    Consumes the completed RSM only — never mutates input.
    """
    diagnostics: list[Diagnostic] = []

    if not isinstance(rsm, dict):
        diagnostics.append(_diag("STYLE-RSM-001", "RSM root MUST be an object", path="$"))
        return diagnostics

    if not isinstance(rsm.get("rsm_version"), str):
        diagnostics.append(_diag("STYLE-RSM-001", "RSM missing rsm_version", path="$.rsm_version"))

    entries = rsm.get("entries")
    if not isinstance(entries, list):
        diagnostics.append(_diag("STYLE-RSM-001", "RSM entries MUST be an array", path="$.entries"))
        return diagnostics

    seen: set[str] = set()
    sorted_entries = sorted(
        (e for e in entries if isinstance(e, dict)),
        key=lambda e: str(e.get("source_id", "")),
    )

    for entry in sorted_entries:
        source_id = entry.get("source_id")
        source_kind = entry.get("source_kind")
        path = f"$.entries[?(@.source_id=='{source_id}')]" if isinstance(source_id, str) else "$.entries[?]"

        if not isinstance(source_id, str):
            diagnostics.append(_diag("STYLE-RSM-002", "Entry missing source_id", path=path))
            continue

        if source_id in seen:
            diagnostics.append(
                _diag(
                    "STYLE-RSM-003",
                    f"Duplicate RSM entry '{source_id}'",
                    path=path,
                    source_id=source_id,
                )
            )
        seen.add(source_id)

        if source_kind not in {"element", "container"}:
            diagnostics.append(
                _diag("STYLE-RSM-002", f"Invalid source_kind '{source_kind}'", path=path, source_id=source_id)
            )

        resolved_style = entry.get("resolved_style")
        if not isinstance(resolved_style, dict):
            diagnostics.append(
                _diag(
                    "STYLE-RSM-004",
                    "resolved_style MUST be an object",
                    path=f"{path}.resolved_style",
                    source_id=source_id,
                )
            )
            continue

        diagnostics.extend(_validate_style_tree(resolved_style, base_path=f"{path}.resolved_style", source_id=source_id))

    return diagnostics


def _validate_style_tree(
    style: dict[str, Any],
    *,
    base_path: str,
    source_id: str,
    section: str | None = None,
) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []

    for key in sorted(style.keys()):
        value = style[key]
        path = f"{base_path}.{key}"

        if key in FORBIDDEN_STYLE_KEYS:
            diagnostics.append(
                _diag(
                    "STYLE_UNKNOWN_PROPERTY",
                    f"Property '{key}' MUST NOT appear in style objects",
                    path=path,
                    source_id=source_id,
                )
            )
            continue

        if section is None:
            if key not in STYLE_SECTIONS:
                diagnostics.append(
                    _diag(
                        "STYLE_UNKNOWN_PROPERTY",
                        f"Unknown style section '{key}'",
                        path=path,
                        source_id=source_id,
                    )
                )
                continue
            if isinstance(value, dict):
                diagnostics.extend(
                    _validate_style_tree(value, base_path=path, source_id=source_id, section=key)
                )
            continue

        allowed = STYLE_SECTIONS.get(section, frozenset())
        if key not in allowed:
            diagnostics.append(
                _diag(
                    "STYLE_UNKNOWN_PROPERTY",
                    f"Unknown property '{section}.{key}'",
                    path=path,
                    source_id=source_id,
                )
            )
            continue

        if isinstance(value, dict):
            if _is_style_leaf(value):
                diagnostics.extend(_validate_style_leaf(value, path=path, source_id=source_id))
            else:
                diagnostics.extend(
                    _validate_style_tree(value, base_path=path, source_id=source_id, section=section)
                )

    return diagnostics


def _validate_style_leaf(leaf: dict[str, Any], *, path: str, source_id: str) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    if "token" in leaf:
        token_name = leaf.get("token")
        diagnostics.append(
            _diag(
                "STYLE_UNRESOLVED_TOKEN",
                f"Unresolved token reference '{token_name}' in resolved style",
                path=path,
                source_id=source_id,
            )
        )
    if "value" not in leaf and "token" not in leaf:
        diagnostics.append(
            _diag(
                "STYLE_INVALID_VALUE",
                "Style leaf MUST contain 'value' or 'token'",
                path=path,
                source_id=source_id,
            )
        )
    return diagnostics


def _is_style_leaf(obj: dict[str, Any]) -> bool:
    if not obj:
        return True
    return "value" in obj or "token" in obj


def _diag(
    code: str,
    message: str,
    *,
    path: str,
    source_id: str | None = None,
    severity: str = "error",
) -> Diagnostic:
    location: dict[str, Any] = {
        "path": path,
        "pipeline_stage": "rsm",
        "validation_category": "structural",
    }
    if source_id:
        location["element_id"] = source_id
        location["source_id"] = source_id
    return Diagnostic(
        category="style",
        code=code,
        severity=severity,  # type: ignore[arg-type]
        message=message,
        location=location,
    )
