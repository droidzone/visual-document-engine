"""Helpers for conformance test document fixtures."""

from __future__ import annotations

import copy
from typing import Any

BASE_DOC_ID = "550e8400-e29b-41d4-a716-446655440000"
BASE_THEME_ID = "00000000-0000-0000-0000-000000000001"


def base_document(**overrides: Any) -> dict[str, Any]:
    doc: dict[str, Any] = {
        "schema_version": "1.0.0",
        "document_id": BASE_DOC_ID,
        "document_version": 1,
        "metadata": {
            "title": "Test",
            "description": null,
            "author": null,
            "created_at": "2026-07-05T10:00:00Z",
            "modified_at": "2026-07-05T10:00:00Z",
            "tags": [],
            "custom": {},
        },
        "theme_ref": {"id": BASE_THEME_ID, "uri": null},
        "variables": {},
        "assets": {},
        "pages": [],
        "containers": [],
        "elements": [],
        "groups": [],
    }
    doc.update(overrides)
    return doc


null = None


def absolute_root(page_id: str = "page_1", root_id: str = "container_root") -> dict[str, Any]:
    return {
        "id": root_id,
        "page_id": page_id,
        "parent_container_id": null,
        "kind": "absolute",
        "label": "Root",
        "layout": {
            "coordinate_space": f"{page_id}_space",
        },
        "child_container_ids": [],
        "child_element_ids": [],
        "extensions": {},
    }


def flow_container(
    container_id: str,
    page_id: str,
    parent_id: str,
    *,
    child_elements: list[str] | None = None,
    child_containers: list[str] | None = None,
    flow_sequence: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "id": container_id,
        "page_id": page_id,
        "parent_container_id": parent_id,
        "kind": "flow",
        "label": container_id,
        "layout": {
            "flow_direction": "vertical",
            "gap": 12,
            "coordinate_space": f"{page_id}_space",
        },
        "flow_sequence": flow_sequence or [],
        "child_container_ids": child_containers or [],
        "child_element_ids": child_elements or [],
        "extensions": {},
    }


def flex_container(
    container_id: str,
    page_id: str,
    parent_id: str,
    *,
    child_elements: list[str] | None = None,
    child_containers: list[str] | None = None,
    flex_direction: str = "row",
) -> dict[str, Any]:
    return {
        "id": container_id,
        "page_id": page_id,
        "parent_container_id": parent_id,
        "kind": "flex",
        "label": container_id,
        "layout": {
            "flex_definition": {"direction": flex_direction, "gap": 8, "wrap": "nowrap"},
            "coordinate_space": f"{page_id}_space",
        },
        "flow_sequence": [],
        "child_container_ids": child_containers or [],
        "child_element_ids": child_elements or [],
        "extensions": {},
    }


def grid_container(
    container_id: str,
    page_id: str,
    parent_id: str,
    *,
    child_elements: list[str],
    cell_assignments: list[dict[str, Any]],
    columns: int = 2,
    rows: int = 2,
) -> dict[str, Any]:
    return {
        "id": container_id,
        "page_id": page_id,
        "parent_container_id": parent_id,
        "kind": "grid",
        "label": container_id,
        "layout": {
            "grid_definition": {"columns": columns, "rows": rows, "gap": 4},
            "cell_assignments": cell_assignments,
            "coordinate_space": f"{page_id}_space",
        },
        "flow_sequence": [],
        "child_container_ids": [],
        "child_element_ids": child_elements,
        "extensions": {},
    }


def overlay_container(
    container_id: str,
    page_id: str,
    parent_id: str,
    *,
    layer: str,
    child_elements: list[str],
) -> dict[str, Any]:
    return {
        "id": container_id,
        "page_id": page_id,
        "parent_container_id": parent_id,
        "kind": "overlay",
        "label": layer,
        "layout": {"coordinate_space": f"{page_id}_space"},
        "child_container_ids": [],
        "child_element_ids": child_elements,
        "extensions": {"overlay_layer": layer},
        "flow_sequence": [],
    }


def text_element(
    element_id: str,
    page_id: str,
    container_id: str,
    *,
    in_flow: bool = True,
    overlay: bool = False,
    style: dict[str, Any] | None = None,
) -> dict[str, Any]:
    el = {
        "id": element_id,
        "plugin_type": "text_block",
        "page_id": page_id,
        "container_id": container_id,
        "metadata": {"label": element_id},
        "layout": {
            "coordinate_space": f"{page_id}_space",
            "constraints": [],
            "z_index": 0,
        },
        "style": style if style is not None else {},
        "behavior": {
            "visibility": {"mode": "always"},
            "locked": False,
            "layout_participation": {
                "flow": "in_flow" if in_flow else "none",
                "overlay": {"enabled": overlay, "repeat": "every_page" if overlay else "none"},
            },
            "pagination": {"keep_together": False},
        },
        "binding": {
            "content": {"expression": "", "format": null, "fallback": ""},
            "visibility": {"condition": null},
        },
        "extensions": {},
    }
    return el


def with_container_style(container: dict[str, Any], style: dict[str, Any]) -> dict[str, Any]:
    """Attach RFC-003 extensions.style inheritance context to a container."""
    updated = copy.deepcopy(container)
    extensions = updated.setdefault("extensions", {})
    if isinstance(extensions, dict):
        extensions["style"] = copy.deepcopy(style)
    return updated


def with_style_catalog(document: dict[str, Any], entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Attach RFC-003 extensions.style_catalog to document."""
    updated = copy.deepcopy(document)
    extensions = updated.setdefault("extensions", {})
    if isinstance(extensions, dict):
        extensions["style_catalog"] = copy.deepcopy(entries)
    return updated


def text_element_with_style_ref(
    element_id: str,
    page_id: str,
    container_id: str,
    *,
    style_ref: str,
    style_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    style: dict[str, Any] = {"style_ref": style_ref}
    if style_overrides:
        style.update(copy.deepcopy(style_overrides))
    return text_element(element_id, page_id, container_id, style=style)


def page(page_id: str, root_container_id: str) -> dict[str, Any]:
    return {
        "id": page_id,
        "label": page_id,
        "layout": {
            "size": {"width": 595.28, "height": 841.89},
            "margin": {"top": 72, "right": 72, "bottom": 72, "left": 72},
            "coordinate_space": {
                "id": f"{page_id}_space",
                "origin": "top_left",
                "unit": "pt",
                "y_axis": "down",
            },
        },
        "master_page_id": null,
        "root_container_id": root_container_id,
    }
