"""Style catalog index — document extensions.style_catalog (RFC-003 §14)."""

from __future__ import annotations

import copy
from typing import Any


def index_style_catalog(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Map catalog_id → style object. Composition only — no validation."""
    catalog: dict[str, dict[str, Any]] = {}
    extensions = document.get("extensions")
    if not isinstance(extensions, dict):
        return catalog
    entries = extensions.get("style_catalog")
    if not isinstance(entries, list):
        return catalog
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        catalog_id = entry.get("catalog_id")
        style = entry.get("style")
        if isinstance(catalog_id, str) and isinstance(style, dict):
            catalog[catalog_id] = copy.deepcopy(style)
    return catalog


def resolve_element_style_ref(element: dict[str, Any]) -> str | None:
    """Return style_ref from element style or extensions (convention)."""
    style = element.get("style")
    if isinstance(style, dict):
        ref = style.get("style_ref")
        if isinstance(ref, str):
            return ref
    extensions = element.get("extensions")
    if isinstance(extensions, dict):
        ref = extensions.get("style_ref")
        if isinstance(ref, str):
            return ref
    return None


def element_inline_style(element: dict[str, Any]) -> dict[str, Any]:
    """Element inline layer — style minus style_ref."""
    style = element.get("style")
    if not isinstance(style, dict):
        return {}
    inline = copy.deepcopy(style)
    inline.pop("style_ref", None)
    return inline
