"""Post-build LLT validation (LLT-* rules)."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic
from vde.stages.llt.nesting import is_nesting_allowed

FORBIDDEN_GEOMETRY_KEYS = frozenset(
    {"x", "y", "width", "height", "bounding_box", "transform", "rotation", "position", "size", "margin"}
)


def validate_llt(llt: dict[str, Any], *, source_document: dict[str, Any] | None = None) -> list[Diagnostic]:
    """Validate constructed LLT without mutating it."""
    diagnostics: list[Diagnostic] = []

    if not isinstance(llt, dict):
        diagnostics.append(_layout_error("LLT-004", "LLT root MUST be an object"))
        return diagnostics

    pages = llt.get("pages")
    if not isinstance(pages, list) or not pages:
        diagnostics.append(_layout_error("LLT-004", "LLT MUST contain at least one page"))
        return diagnostics

    seen_elements: dict[str, str] = {}
    document_elements = _document_element_ids(source_document)

    for page_index, page in enumerate(pages):
        if not isinstance(page, dict):
            continue
        root = page.get("root")
        if not isinstance(root, dict):
            diagnostics.append(_layout_error("LLT-004", "Page missing root node", path=f"$.pages[{page_index}]"))
            continue
        _walk_node(
            root,
            diagnostics,
            seen_elements,
            parent_kind=None,
            path=f"$.pages[{page_index}].root",
        )

    for element_id, path in seen_elements.items():
        if element_id in seen_elements and list(seen_elements).count(element_id) > 1:
            pass

    duplicates = _find_duplicate_elements(seen_elements)
    for element_id, paths in duplicates.items():
        diagnostics.append(
            _layout_error(
                "LLT-003",
                f"Element '{element_id}' has multiple parents in LLT",
                path=paths[0],
                element_id=element_id,
            )
        )

    if source_document is not None:
        for element_id in document_elements:
            if element_id not in seen_elements:
                diagnostics.append(
                    _layout_error(
                        "LAYOUT_ELEMENT_ORPHAN",
                        f"Document element '{element_id}' missing from LLT",
                        element_id=element_id,
                    )
                )

    _scan_forbidden_geometry(llt, diagnostics, path="$")
    return diagnostics


def _walk_node(
    node: dict[str, Any],
    diagnostics: list[Diagnostic],
    seen_elements: dict[str, str],
    *,
    parent_kind: str | None,
    path: str,
) -> None:
    node_type = node.get("node_type")
    source_id = node.get("source_id")

    if node_type == "container":
        kind = node.get("container_kind")
        if not isinstance(kind, str):
            diagnostics.append(_layout_error("LLT-006", "Container missing container_kind", path=path))
            return
        if parent_kind is not None and not is_nesting_allowed(parent_kind, kind):
            diagnostics.append(
                _layout_error(
                    "LLT-006",
                    f"Invalid container nesting: {parent_kind} → {kind}",
                    path=path,
                    source_id=source_id if isinstance(source_id, str) else None,
                )
            )
        child_ids: list[str] = []
        for child_index, child in enumerate(node.get("children", [])):
            if not isinstance(child, dict):
                continue
            child_source = child.get("source_id")
            if isinstance(child_source, str):
                if child_source in child_ids:
                    diagnostics.append(
                        _layout_error(
                            "LLT-007",
                            f"Duplicate child '{child_source}' under container",
                            path=f"{path}.children[{child_index}]",
                        )
                    )
                child_ids.append(child_source)
            if child.get("node_type") == "element" and isinstance(child_source, str):
                if child_source in seen_elements:
                    diagnostics.append(
                        _layout_error(
                            "LAYOUT_ELEMENT_DUPLICATE",
                            f"Duplicate element node '{child_source}'",
                            path=f"{path}.children[{child_index}]",
                            element_id=child_source,
                        )
                    )
                seen_elements[child_source] = f"{path}.children[{child_index}]"
            _walk_node(
                child,
                diagnostics,
                seen_elements,
                parent_kind=kind,
                path=f"{path}.children[{child_index}]",
            )
    elif node_type == "element":
        role = node.get("layout_role")
        participation = node.get("layout_participation", {})
        overlay = participation.get("overlay", {}) if isinstance(participation, dict) else {}
        if parent_kind == "flow" and overlay.get("enabled"):
            diagnostics.append(
                _layout_error(
                    "LLT-005",
                    "Overlay element MUST NOT appear under flow container",
                    path=path,
                    element_id=source_id if isinstance(source_id, str) else None,
                )
            )
        if parent_kind == "overlay" and role != "overlay_child":
            diagnostics.append(
                _layout_error(
                    "LLT-005",
                    "Element under overlay container MUST have layout_role overlay_child",
                    path=path,
                    element_id=source_id if isinstance(source_id, str) else None,
                )
            )
        if parent_kind == "flex" and role != "flex_item":
            diagnostics.append(
                _layout_error("LAYOUT_FLEX_NON_ITEM", "Flex container child MUST be flex_item", path=path)
            )


def _find_duplicate_elements(seen: dict[str, str]) -> dict[str, list[str]]:
    # seen maps element_id -> first path; duplicates caught during walk
    return {}


def _document_element_ids(document: dict[str, Any] | None) -> set[str]:
    if document is None:
        return set()
    elements = document.get("elements", [])
    if not isinstance(elements, list):
        return set()
    return {item["id"] for item in elements if isinstance(item, dict) and isinstance(item.get("id"), str)}


def _scan_forbidden_geometry(value: Any, diagnostics: list[Diagnostic], *, path: str) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key in FORBIDDEN_GEOMETRY_KEYS and key not in {"grid_definition", "flex_definition"}:
                if key in {"position", "size", "margin"} and path.endswith("layout_participation"):
                    continue
                if key in {"width", "height"} and "grid_definition" in value:
                    continue
                # Only flag geometry on layout nodes at known bad locations
                if path.endswith("root") or ".children" in path:
                    if key in FORBIDDEN_GEOMETRY_KEYS - {"position", "size", "margin"}:
                        diagnostics.append(
                            _layout_error(
                                "LLT-006",
                                f"LLT MUST NOT contain geometry field '{key}'",
                                path=f"{path}.{key}",
                            )
                        )
            _scan_forbidden_geometry(child, diagnostics, path=f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _scan_forbidden_geometry(item, diagnostics, path=f"{path}[{index}]")


def _layout_error(
    code: str,
    message: str,
    *,
    path: str = "$",
    element_id: str | None = None,
    source_id: str | None = None,
) -> Diagnostic:
    location: dict[str, Any] = {"path": path, "pipeline_stage": "llt"}
    if element_id:
        location["element_id"] = element_id
    if source_id:
        location["source_id"] = source_id
    return Diagnostic(category="layout", code=code, severity="error", message=message, location=location)
