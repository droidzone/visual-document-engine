"""Stage 3.2 — verbatim document style copy (no merge, no resolution)."""

from __future__ import annotations

import copy
from typing import Any


def index_document_styles(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """
    Map source_id → declared style object.

    Elements: RFC-001 `elements[].style`.
    Containers: RFC-003 `extensions.style` convention (inheritance context only).
    """
    styles: dict[str, dict[str, Any]] = {}
    for element in document.get("elements", []):
        if not isinstance(element, dict):
            continue
        element_id = element.get("id")
        style = element.get("style")
        if isinstance(element_id, str) and isinstance(style, dict):
            styles[element_id] = copy.deepcopy(style)
    for container in document.get("containers", []):
        if not isinstance(container, dict):
            continue
        container_id = container.get("id")
        extensions = container.get("extensions")
        if not isinstance(container_id, str) or not isinstance(extensions, dict):
            continue
        style = extensions.get("style")
        if isinstance(style, dict):
            styles[container_id] = copy.deepcopy(style)
    return styles


def local_style_for_node(source_id: str, source_kind: str, styles: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Return the locally declared style for a node (no inheritance)."""
    return copy.deepcopy(styles.get(source_id, {}))


def count_inline_styles(entries: list[dict[str, Any]]) -> int:
    return sum(
        1
        for entry in entries
        if isinstance(entry.get("resolved_style"), dict) and bool(entry["resolved_style"])
    )


def count_token_references(value: Any) -> int:
    """Count `{ \"token\": ... }` object leaves in a style tree (stats only — no resolution in 3.2)."""
    if isinstance(value, dict):
        count = 1 if "token" in value else 0
        for key, child in value.items():
            if key != "token":
                count += count_token_references(child)
        return count
    if isinstance(value, list):
        return sum(count_token_references(item) for item in value)
    return 0


def count_entries_token_references(entries: list[dict[str, Any]]) -> int:
    total = 0
    for entry in entries:
        style = entry.get("resolved_style")
        if isinstance(style, dict):
            total += count_token_references(style)
    return total
