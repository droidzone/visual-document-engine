"""RFC-001 document validation (VAL-* rules)."""

from __future__ import annotations

import re
import uuid
from typing import Any

from vde.diagnostics import Diagnostic
from vde.models.document import REQUIRED_TOP_LEVEL_FIELDS

SEMVER_PATTERN = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)

# Minimal built-in registry until RFC-007 plugin loader lands.
BUILTIN_PLUGIN_TYPES = frozenset({"text_block", "image", "table", "line", "rectangle"})

MAX_ELEMENTS = 10_000
MAX_CONTAINERS = 1_000
MAX_PAGES = 500
MAX_NESTING_DEPTH = 32
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024


def validate_document(document: Any, *, raw_bytes: bytes | None = None) -> list[Diagnostic]:
    """Run RFC-001 §13 structural validation. Does not mutate the document."""
    diagnostics: list[Diagnostic] = []

    if not isinstance(document, dict):
        diagnostics.append(_error("VALID_NOT_OBJECT", "Document root MUST be a JSON object", path="$"))
        return diagnostics

    _check_required_fields(document, diagnostics)
    if diagnostics:
        return diagnostics

    _check_semver(document, diagnostics)
    _check_document_id(document, diagnostics)
    _check_limits(document, raw_bytes, diagnostics)
    _check_unique_ids(document, diagnostics)
    _check_references(document, diagnostics)
    _check_container_cycles(document, diagnostics)
    _check_flow_sequence(document, diagnostics)
    _check_overlay_flow(document, diagnostics)
    _check_binding_values(document, diagnostics)
    _check_theme_ref(document, diagnostics)
    _check_assets(document, diagnostics)
    _check_elements(document, diagnostics)
    _check_plugin_types(document, diagnostics)

    return diagnostics


def _loc(path: str, **extra: Any) -> dict[str, Any]:
    location: dict[str, Any] = {"path": path, "pipeline_stage": "validation"}
    location.update(extra)
    return location


def _error(code: str, message: str, *, path: str = "$", **extra: Any) -> Diagnostic:
    return Diagnostic(
        category="validation",
        code=code,
        severity="error",
        message=message,
        location=_loc(path, **extra),
    )


def _warning(code: str, message: str, *, path: str = "$", **extra: Any) -> Diagnostic:
    return Diagnostic(
        category="validation",
        code=code,
        severity="warning",
        message=message,
        location=_loc(path, **extra),
    )


def _check_required_fields(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for field in REQUIRED_TOP_LEVEL_FIELDS:
        if field not in document:
            diagnostics.append(
                _error("VAL-001", f"Required top-level field '{field}' is missing", path=f"$.{field}")
            )


def _check_semver(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    version = document.get("schema_version")
    if not isinstance(version, str) or not SEMVER_PATTERN.match(version):
        diagnostics.append(_error("VAL-002", "schema_version MUST be a valid semver string", path="$.schema_version"))


def _check_document_id(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    doc_id = document.get("document_id")
    if not isinstance(doc_id, str):
        diagnostics.append(_error("VAL-003", "document_id MUST be a string UUID", path="$.document_id"))
        return
    try:
        uuid.UUID(doc_id)
    except ValueError:
        diagnostics.append(_error("VAL-003", "document_id MUST be a valid UUID", path="$.document_id"))


def _check_limits(document: dict[str, Any], raw_bytes: bytes | None, diagnostics: list[Diagnostic]) -> None:
    if raw_bytes is not None and len(raw_bytes) > MAX_DOCUMENT_BYTES:
        diagnostics.append(_error("VAL-104", f"Document exceeds {MAX_DOCUMENT_BYTES} byte limit", path="$"))

    elements = document.get("elements", [])
    containers = document.get("containers", [])
    pages = document.get("pages", [])

    if isinstance(elements, list) and len(elements) > MAX_ELEMENTS:
        diagnostics.append(_error("VAL-100", f"Document exceeds {MAX_ELEMENTS} elements", path="$.elements"))
    if isinstance(containers, list) and len(containers) > MAX_CONTAINERS:
        diagnostics.append(_error("VAL-101", f"Document exceeds {MAX_CONTAINERS} containers", path="$.containers"))
    if isinstance(pages, list) and len(pages) > MAX_PAGES:
        diagnostics.append(_error("VAL-102", f"Document exceeds {MAX_PAGES} pages", path="$.pages"))

    if isinstance(containers, list):
        for index, container in enumerate(containers):
            if not isinstance(container, dict):
                continue
            depth = _container_depth(container["id"], containers)
            if depth > MAX_NESTING_DEPTH:
                diagnostics.append(
                    _error(
                        "VAL-103",
                        f"Container nesting depth exceeds {MAX_NESTING_DEPTH}",
                        path=f"$.containers[{index}]",
                        element_id=container.get("id"),
                    )
                )


def _container_depth(container_id: str, containers: list[Any]) -> int:
    by_id = {c["id"]: c for c in containers if isinstance(c, dict) and "id" in c}
    depth = 0
    current = container_id
    seen: set[str] = set()
    while current in by_id:
        if current in seen:
            return depth
        seen.add(current)
        depth += 1
        parent = by_id[current].get("parent_container_id")
        if parent is None:
            break
        current = parent
    return depth


def _check_unique_ids(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for collection, label in (
        ("pages", "page"),
        ("containers", "container"),
        ("elements", "element"),
        ("groups", "group"),
    ):
        items = document.get(collection, [])
        if not isinstance(items, list):
            continue
        seen: set[str] = set()
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            item_id = item.get("id")
            if not isinstance(item_id, str):
                diagnostics.append(
                    _error("VAL-004", f"{label} id MUST be a string", path=f"$.{collection}[{index}].id")
                )
                continue
            if item_id in seen:
                diagnostics.append(
                    _error(
                        "VAL-004",
                        f"Duplicate {label} id '{item_id}'",
                        path=f"$.{collection}[{index}].id",
                        element_id=item_id if label == "element" else None,
                    )
                )
            seen.add(item_id)


def _check_references(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    page_ids = _ids(document, "pages")
    container_ids = _ids(document, "containers")
    element_ids = _ids(document, "elements")

    containers_by_id = {
        c["id"]: c for c in document.get("containers", []) if isinstance(c, dict) and isinstance(c.get("id"), str)
    }

    for index, page in enumerate(document.get("pages", [])):
        if not isinstance(page, dict):
            continue
        root_id = page.get("root_container_id")
        if isinstance(root_id, str) and root_id not in container_ids:
            diagnostics.append(
                _error(
                    "VAL-013",
                    f"Page root_container_id '{root_id}' does not resolve",
                    path=f"$.pages[{index}].root_container_id",
                    page_id=page.get("id"),
                )
            )

    for index, container in enumerate(document.get("containers", [])):
        if not isinstance(container, dict):
            continue
        page_id = container.get("page_id")
        if isinstance(page_id, str) and page_id not in page_ids:
            diagnostics.append(
                _error(
                    "VAL-005",
                    f"container page_id '{page_id}' does not resolve",
                    path=f"$.containers[{index}].page_id",
                )
            )
        parent_id = container.get("parent_container_id")
        if parent_id is not None and parent_id not in container_ids:
            diagnostics.append(
                _error(
                    "VAL-005",
                    f"parent_container_id '{parent_id}' does not resolve",
                    path=f"$.containers[{index}].parent_container_id",
                )
            )
        for child_key in ("child_container_ids", "child_element_ids"):
            for child_index, child_id in enumerate(container.get(child_key, [])):
                target_ids = container_ids if child_key == "child_container_ids" else element_ids
                if isinstance(child_id, str) and child_id not in target_ids:
                    diagnostics.append(
                        _error(
                            "VAL-005",
                            f"Reference '{child_id}' in {child_key} does not resolve",
                            path=f"$.containers[{index}].{child_key}[{child_index}]",
                        )
                    )

    for index, element in enumerate(document.get("elements", [])):
        if not isinstance(element, dict):
            continue
        page_id = element.get("page_id")
        if isinstance(page_id, str) and page_id not in page_ids:
            diagnostics.append(
                _error(
                    "VAL-005",
                    f"element page_id '{page_id}' does not resolve",
                    path=f"$.elements[{index}].page_id",
                    element_id=element.get("id"),
                )
            )


def _check_container_cycles(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    containers = [c for c in document.get("containers", []) if isinstance(c, dict)]
    by_id = {c["id"]: c for c in containers if isinstance(c.get("id"), str)}

    for index, container in enumerate(containers):
        container_id = container.get("id")
        if not isinstance(container_id, str):
            continue
        visited: set[str] = set()
        current: str | None = container_id
        while current is not None:
            if current in visited:
                diagnostics.append(
                    _error(
                        "VAL-006",
                        f"Cycle detected in container parent chain at '{current}'",
                        path=f"$.containers[{index}]",
                    )
                )
                break
            visited.add(current)
            parent = by_id.get(current, {}).get("parent_container_id")
            current = parent if isinstance(parent, str) else None


def _check_flow_sequence(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for index, container in enumerate(document.get("containers", [])):
        if not isinstance(container, dict):
            continue
        child_elements = set(container.get("child_element_ids", []))
        for seq_index, element_id in enumerate(container.get("flow_sequence", [])):
            if isinstance(element_id, str) and element_id not in child_elements:
                diagnostics.append(
                    _error(
                        "VAL-007",
                        f"flow_sequence id '{element_id}' is not in child_element_ids",
                        path=f"$.containers[{index}].flow_sequence[{seq_index}]",
                    )
                )


def _check_overlay_flow(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for index, element in enumerate(document.get("elements", [])):
        if not isinstance(element, dict):
            continue
        behavior = element.get("behavior", {})
        if not isinstance(behavior, dict):
            continue
        participation = behavior.get("layout_participation", {})
        if not isinstance(participation, dict):
            continue
        overlay = participation.get("overlay", {})
        if not isinstance(overlay, dict):
            continue
        if overlay.get("enabled") is True and participation.get("flow") != "none":
            diagnostics.append(
                _error(
                    "VAL-008",
                    "overlay.enabled requires layout_participation.flow to be 'none'",
                    path=f"$.elements[{index}].behavior.layout_participation",
                    element_id=element.get("id"),
                )
            )


def _check_binding_values(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for index, element in enumerate(document.get("elements", [])):
        if not isinstance(element, dict):
            continue
        binding = element.get("binding", {})
        if not isinstance(binding, dict):
            continue
        content = binding.get("content", {})
        if isinstance(content, dict) and "value" in content:
            diagnostics.append(
                _error(
                    "VAL-010",
                    "Resolved binding value 'content.value' MUST NOT appear in document JSON",
                    path=f"$.elements[{index}].binding.content.value",
                    element_id=element.get("id"),
                )
            )


def _check_theme_ref(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    theme_ref = document.get("theme_ref")
    if not isinstance(theme_ref, dict):
        diagnostics.append(_error("VAL-011", "theme_ref MUST be an object", path="$.theme_ref"))
        return
    theme_id = theme_ref.get("id")
    uri = theme_ref.get("uri")
    if theme_id is not None and uri is not None:
        diagnostics.append(
            _error("VAL-011", "theme_ref MUST have at most one of id or uri non-null", path="$.theme_ref")
        )


def _check_assets(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    assets = document.get("assets")
    if not isinstance(assets, dict):
        diagnostics.append(_error("VAL-012", "assets MUST be an object", path="$.assets"))
        return
    for asset_id, entry in assets.items():
        if not isinstance(entry, dict):
            diagnostics.append(_error("VAL-012", f"Asset '{asset_id}' MUST be an object", path=f"$.assets.{asset_id}"))
            continue
        if "uri" in entry:
            diagnostics.append(
                _error(
                    "VAL-012",
                    f"Asset '{asset_id}' MUST NOT contain inline uri field",
                    path=f"$.assets.{asset_id}.uri",
                )
            )


def _check_elements(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    containers_by_id = {
        c["id"]: c for c in document.get("containers", []) if isinstance(c, dict) and isinstance(c.get("id"), str)
    }

    for index, element in enumerate(document.get("elements", [])):
        if not isinstance(element, dict):
            diagnostics.append(_error("VAL-015", "Each element MUST be an object", path=f"$.elements[{index}]"))
            continue

        for section in ("layout", "style", "behavior", "binding", "metadata", "extensions"):
            if section not in element:
                diagnostics.append(
                    _error(
                        "VAL-001",
                        f"Element missing required section '{section}'",
                        path=f"$.elements[{index}].{section}",
                        element_id=element.get("id"),
                    )
                )

        container_id = element.get("container_id")
        if container_id is None:
            diagnostics.append(
                _error(
                    "VAL-015",
                    "Element container_id MUST NOT be null",
                    path=f"$.elements[{index}].container_id",
                    element_id=element.get("id"),
                )
            )
        elif not isinstance(container_id, str) or container_id not in containers_by_id:
            diagnostics.append(
                _error(
                    "VAL-015",
                    f"Element container_id '{container_id}' does not resolve",
                    path=f"$.elements[{index}].container_id",
                    element_id=element.get("id"),
                )
            )
        else:
            page_id = element.get("page_id")
            container = containers_by_id[container_id]
            if isinstance(page_id, str) and page_id != container.get("page_id"):
                diagnostics.append(
                    _error(
                        "VAL-014",
                        "Element page_id MUST match owning container page_id",
                        path=f"$.elements[{index}].page_id",
                        element_id=element.get("id"),
                        page_id=page_id,
                    )
                )


def _check_plugin_types(document: dict[str, Any], diagnostics: list[Diagnostic]) -> None:
    for index, element in enumerate(document.get("elements", [])):
        if not isinstance(element, dict):
            continue
        plugin_type = element.get("plugin_type")
        if not isinstance(plugin_type, str) or not plugin_type:
            diagnostics.append(
                _error(
                    "VAL-009",
                    "Element plugin_type MUST be a non-empty string",
                    path=f"$.elements[{index}].plugin_type",
                    element_id=element.get("id"),
                )
            )
        elif plugin_type not in BUILTIN_PLUGIN_TYPES:
            diagnostics.append(
                _warning(
                    "VALID_UNKNOWN_PLUGIN",
                    f"plugin_type '{plugin_type}' is not in the built-in registry (RFC-007 pending)",
                    path=f"$.elements[{index}].plugin_type",
                    element_id=element.get("id"),
                )
            )


def _ids(document: dict[str, Any], collection: str) -> set[str]:
    items = document.get(collection, [])
    if not isinstance(items, list):
        return set()
    return {item["id"] for item in items if isinstance(item, dict) and isinstance(item.get("id"), str)}
