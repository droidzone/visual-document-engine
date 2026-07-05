"""Build Logical Layout Tree from normalized RFC-001 document."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from vde.diagnostics import Diagnostic
from vde.models.ir_manifest import LLT_IR_VERSION, LLT_STAGE_VERSION, build_manifest
from vde.stages.llt.nesting import is_nesting_allowed
from vde import __version__ as COMPILER_VERSION


@dataclass
class LltBuildResult:
    llt: dict[str, Any] | None
    diagnostics: list[Diagnostic] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.llt is not None and not any(d.severity == "error" for d in self.diagnostics)


def build_llt(document: dict[str, Any]) -> LltBuildResult:
    """Convert normalized document to LLT. Does not mutate input."""
    result = LltBuildResult(llt=None)
    containers = _index(document.get("containers", []), "containers")
    elements = _index(document.get("elements", []), "elements")
    pages = document.get("pages", [])
    groups = document.get("groups", [])

    if not isinstance(pages, list):
        _add_error(result, "LLT-004", "pages MUST be an array", path="$.pages")
        return result

    group_refs = _build_group_refs(groups)
    included_elements: set[str] = set()
    page_entries: list[dict[str, Any]] = []

    for page_index, page in enumerate(pages):
        if not isinstance(page, dict):
            continue
        page_id = page.get("id")
        root_id = page.get("root_container_id")
        if not isinstance(page_id, str) or not isinstance(root_id, str):
            _add_error(result, "LLT-004", "Page missing id or root_container_id", path=f"$.pages[{page_index}]")
            continue
        if root_id not in containers:
            _add_error(result, "LLT-004", f"Missing root container '{root_id}'", path=f"$.pages[{page_index}]")
            continue

        root_node = _build_container_node(
            result,
            container_id=root_id,
            containers=containers,
            elements=elements,
            group_refs=group_refs,
            parent_kind=None,
            included_elements=included_elements,
            visited_containers=set(),
            path_prefix=f"$.pages[{page_index}]",
        )
        if root_node is None:
            continue
        page_entries.append({"page_id": page_id, "root": root_node})

    if _has_errors(result):
        return result

    for element_id in elements:
        if element_id not in included_elements:
            _add_error(
                result,
                "LAYOUT_ELEMENT_ORPHAN",
                f"Document element '{element_id}' missing from LLT",
                path=f"$.elements",
                element_id=element_id,
            )

    if _has_errors(result):
        return result

    stats = _count_nodes(page_entries)
    manifest = build_manifest(
        ir_type="LLT",
        ir_version=LLT_IR_VERSION,
        stage_version=LLT_STAGE_VERSION,
        source_schema=str(document.get("schema_version", "1.0.0")),
        source_document=document,
        compiler_version=COMPILER_VERSION,
    )
    result.llt = {
        "manifest": manifest,
        "llt_version": LLT_IR_VERSION,
        "document_id": document.get("document_id"),
        "pages": page_entries,
    }
    result.stats = stats
    return result


def _build_container_node(
    result: LltBuildResult,
    *,
    container_id: str,
    containers: dict[str, dict[str, Any]],
    elements: dict[str, dict[str, Any]],
    group_refs: dict[str, str],
    parent_kind: str | None,
    included_elements: set[str],
    visited_containers: set[str],
    path_prefix: str,
) -> dict[str, Any] | None:
    if container_id in visited_containers:
        _add_error(
            result,
            "LAYOUT_FLOW_CYCLE",
            f"Container cycle detected at '{container_id}'",
            path=path_prefix,
            source_id=container_id,
        )
        return None
    visited_containers = visited_containers | {container_id}

    container = containers.get(container_id)
    if container is None:
        _add_error(result, "LLT-004", f"Container '{container_id}' not found", path=path_prefix)
        return None

    kind = container.get("kind")
    if kind not in {"absolute", "flow", "overlay", "grid", "flex"}:
        _add_error(result, "LLT-006", f"Unknown container kind '{kind}'", path=path_prefix, source_id=container_id)
        return None

    if parent_kind is not None and not is_nesting_allowed(parent_kind, kind):
        code = "LAYOUT_FLOW_IN_OVERLAY" if parent_kind == "overlay" and kind == "flow" else "LAYOUT_INVALID_NESTING"
        _add_error(
            result,
            code,
            f"Invalid nesting: {parent_kind} container cannot contain {kind} container",
            path=path_prefix,
            source_id=container_id,
        )
        return None

    child_specs = _ordered_children(container, kind, result, path_prefix)
    if _has_errors(result):
        return None

    children: list[dict[str, Any]] = []
    seen_child_ids: set[str] = set()

    for spec in child_specs:
        child_id = spec["id"]
        if child_id in seen_child_ids:
            _add_error(
                result,
                "LLT-007",
                f"Duplicate child '{child_id}' under container '{container_id}'",
                path=path_prefix,
                source_id=container_id,
            )
            return None
        seen_child_ids.add(child_id)

        if spec["type"] == "container":
            child_kind = containers[child_id].get("kind")
            if parent_kind == "flow" and child_kind == "overlay":
                _add_error(
                    result,
                    "LLT-005",
                    "Overlay container MUST NOT appear under flow container",
                    path=path_prefix,
                    source_id=child_id,
                )
                return None
            child_node = _build_container_node(
                result,
                container_id=child_id,
                containers=containers,
                elements=elements,
                group_refs=group_refs,
                parent_kind=kind,
                included_elements=included_elements,
                visited_containers=visited_containers,
                path_prefix=f"{path_prefix}.children",
            )
            if child_node is None:
                return None
            children.append(child_node)
        else:
            element_node = _build_element_node(
                result,
                element_id=child_id,
                elements=elements,
                group_refs=group_refs,
                parent_kind=kind,
                included_elements=included_elements,
                path_prefix=path_prefix,
            )
            if element_node is None:
                return None
            children.append(element_node)

    node: dict[str, Any] = {
        "node_type": "container",
        "source_id": container_id,
        "container_kind": kind,
        "children": children,
    }
    _attach_container_fields(node, container, kind)

    if not children:
        result.diagnostics.append(
            Diagnostic(
                category="layout",
                code="LAYOUT_CONTAINER_EMPTY",
                severity="warning",
                message=f"Container '{container_id}' has no children",
                location={"path": path_prefix, "pipeline_stage": "llt", "source_id": container_id},
            )
        )

    if kind == "grid":
        _validate_grid_assignments(result, node, container, path_prefix)

    return node


def _build_element_node(
    result: LltBuildResult,
    *,
    element_id: str,
    elements: dict[str, dict[str, Any]],
    group_refs: dict[str, str],
    parent_kind: str,
    included_elements: set[str],
    path_prefix: str,
) -> dict[str, Any] | None:
    if element_id in included_elements:
        _add_error(
            result,
            "LAYOUT_ELEMENT_DUPLICATE",
            f"Duplicate element node '{element_id}' in LLT",
            path=path_prefix,
            element_id=element_id,
        )
        return None

    element = elements.get(element_id)
    if element is None:
        _add_error(result, "LLT-004", f"Element '{element_id}' not found", path=path_prefix)
        return None

    participation = _layout_participation(element)
    overlay_enabled = participation.get("overlay", {}).get("enabled") is True
    flow_mode = participation.get("flow")

    if overlay_enabled and flow_mode != "none":
        _add_error(
            result,
            "LAYOUT_OVERLAY_FLOW_CONFLICT",
            f"Element '{element_id}' has overlay.enabled with flow != none",
            path=path_prefix,
            element_id=element_id,
        )
        return None

    if parent_kind == "flow":
        if overlay_enabled or flow_mode == "none":
            _add_error(
                result,
                "LAYOUT_OVERLAY_IN_FLOW",
                f"Element '{element_id}' MUST NOT be direct child of flow container",
                path=path_prefix,
                element_id=element_id,
            )
            return None
        layout_role = "flow_child"
    elif parent_kind == "overlay":
        if not overlay_enabled:
            _add_error(
                result,
                "LLT-005",
                f"Element '{element_id}' MUST have overlay enabled under overlay container",
                path=path_prefix,
                element_id=element_id,
            )
            return None
        layout_role = "overlay_child"
    elif parent_kind == "flex":
        layout_role = "flex_item"
    elif parent_kind == "grid":
        layout_role = "grid_cell"
    else:
        layout_role = "absolute_child"

    included_elements.add(element_id)

    node: dict[str, Any] = {
        "node_type": "element",
        "source_id": element_id,
        "layout_role": layout_role,
        "layout_participation": participation,
    }

    if element_id in group_refs:
        node["group_ref"] = group_refs[element_id]

    layout = element.get("layout", {})
    if isinstance(layout, dict):
        if "sizing_mode" in layout and isinstance(layout["sizing_mode"], str):
            node["sizing_mode"] = layout["sizing_mode"]
        elif layout_role == "flow_child":
            node["sizing_mode"] = "auto"
        elif layout_role == "absolute_child":
            node["sizing_mode"] = "content"
        if "overflow" in layout and isinstance(layout["overflow"], str):
            node["overflow"] = layout["overflow"]
        elif layout_role == "flow_child":
            node["overflow"] = "visible"

    if parent_kind == "flex" and isinstance(layout, dict):
        flex_item = layout.get("flex_item")
        if isinstance(flex_item, dict):
            node["flex_item"] = flex_item

    return node


def _ordered_children(
    container: dict[str, Any],
    kind: str,
    result: LltBuildResult,
    path_prefix: str,
) -> list[dict[str, str]]:
    child_elements = [eid for eid in container.get("child_element_ids", []) if isinstance(eid, str)]
    child_containers = [cid for cid in container.get("child_container_ids", []) if isinstance(cid, str)]
    flow_sequence = [eid for eid in container.get("flow_sequence", []) if isinstance(eid, str)]

    if kind == "flow" and flow_sequence:
        for element_id in flow_sequence:
            if element_id not in child_elements:
                _add_error(
                    result,
                    "LAYOUT_FLOW_SEQUENCE_MISMATCH",
                    f"flow_sequence id '{element_id}' not in child_element_ids",
                    path=f"{path_prefix}.flow_sequence",
                )
        if not flow_sequence:
            return []
        ordered_elements = [eid for eid in flow_sequence if eid in child_elements]
        if len(ordered_elements) != len(flow_sequence):
            _add_error(result, "LLT-008", "flow_sequence ordering violation", path=f"{path_prefix}.flow_sequence")
            return []
        trailing_elements = [eid for eid in child_elements if eid not in flow_sequence]
        specs = [{"type": "element", "id": eid} for eid in ordered_elements + trailing_elements]
        specs.extend({"type": "container", "id": cid} for cid in child_containers)
        return specs

    if kind == "overlay":
        specs = [{"type": "element", "id": eid} for eid in child_elements]
        specs.extend({"type": "container", "id": cid} for cid in child_containers)
        return specs

    specs: list[dict[str, str]] = []
    specs.extend({"type": "element", "id": eid} for eid in child_elements)
    specs.extend({"type": "container", "id": cid} for cid in child_containers)
    return specs


def _attach_container_fields(node: dict[str, Any], container: dict[str, Any], kind: str) -> None:
    layout = container.get("layout", {})
    if not isinstance(layout, dict):
        layout = {}

    flow_sequence = container.get("flow_sequence", [])
    if kind == "flow":
        if layout.get("flow_direction"):
            node["flow_direction"] = layout["flow_direction"]
        node["child_ordering"] = "flow_sequence" if flow_sequence else "natural"
        if layout.get("gap") is not None:
            node["gap_policy"] = "container_declared"
    elif kind == "absolute" and (container.get("child_element_ids") or container.get("child_container_ids")):
        node["child_ordering"] = "natural"
    elif kind == "overlay":
        extensions = container.get("extensions")
        if isinstance(extensions, dict):
            overlay_layer = extensions.get("overlay_layer")
            if isinstance(overlay_layer, str):
                node["overlay_layer"] = overlay_layer
            overlay_scope = extensions.get("overlay_scope")
            if isinstance(overlay_scope, str):
                node["overlay_scope"] = overlay_scope
            repeat_policy = extensions.get("repeat_policy")
            if isinstance(repeat_policy, str):
                node["repeat_policy"] = repeat_policy
    elif kind == "grid":
        grid_def = layout.get("grid_definition")
        if isinstance(grid_def, dict):
            node["grid_definition"] = grid_def
        cell_assignments = layout.get("cell_assignments")
        if isinstance(cell_assignments, list):
            node["cell_assignments"] = cell_assignments
    elif kind == "flex":
        flex_def = layout.get("flex_definition")
        if isinstance(flex_def, dict):
            node["flex_definition"] = flex_def


def _validate_grid_assignments(
    result: LltBuildResult,
    node: dict[str, Any],
    container: dict[str, Any],
    path_prefix: str,
) -> None:
    layout = container.get("layout", {})
    if not isinstance(layout, dict):
        return
    assignments = layout.get("cell_assignments", [])
    if not isinstance(assignments, list) or not assignments:
        return
    assigned = {a.get("element_id") for a in assignments if isinstance(a, dict)}
    for child in node.get("children", []):
        if not isinstance(child, dict) or child.get("node_type") != "element":
            continue
        source_id = child.get("source_id")
        if isinstance(source_id, str) and source_id not in assigned:
            _add_error(
                result,
                "LAYOUT_GRID_UNPLACED_CHILD",
                f"Grid element '{source_id}' lacks cell assignment",
                path=path_prefix,
                element_id=source_id,
            )


def _layout_participation(element: dict[str, Any]) -> dict[str, Any]:
    behavior = element.get("behavior", {})
    if not isinstance(behavior, dict):
        return {"flow": "in_flow", "overlay": {"enabled": False, "repeat": "none"}}
    participation = behavior.get("layout_participation", {})
    if not isinstance(participation, dict):
        return {"flow": "in_flow", "overlay": {"enabled": False, "repeat": "none"}}
    flow = participation.get("flow", "in_flow")
    overlay = participation.get("overlay", {})
    if not isinstance(overlay, dict):
        overlay = {"enabled": False, "repeat": "none"}
    return {
        "flow": flow,
        "overlay": {
            "enabled": bool(overlay.get("enabled", False)),
            "repeat": overlay.get("repeat", "none"),
        },
    }


def _build_group_refs(groups: list[Any]) -> dict[str, str]:
    refs: dict[str, str] = {}
    if not isinstance(groups, list):
        return refs
    for group in groups:
        if not isinstance(group, dict):
            continue
        group_id = group.get("id")
        if not isinstance(group_id, str):
            continue
        for element_id in group.get("element_ids", []):
            if isinstance(element_id, str):
                refs[element_id] = group_id
    return refs


def _index(items: list[Any], label: str) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    if not isinstance(items, list):
        return indexed
    for item in items:
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            indexed[item["id"]] = item
    return indexed


def _count_nodes(pages: list[dict[str, Any]]) -> dict[str, int]:
    pages_count = len(pages)
    containers = 0
    elements = 0
    nodes = 0

    def walk(node: dict[str, Any]) -> None:
        nonlocal containers, elements, nodes
        nodes += 1
        if node.get("node_type") == "container":
            containers += 1
        elif node.get("node_type") == "element":
            elements += 1
        for child in node.get("children", []):
            if isinstance(child, dict):
                walk(child)

    for page in pages:
        root = page.get("root")
        if isinstance(root, dict):
            walk(root)

    return {
        "pages": pages_count,
        "containers": containers,
        "elements": elements,
        "nodes_created": nodes,
    }


def _has_errors(result: LltBuildResult) -> bool:
    return any(d.severity == "error" for d in result.diagnostics)


def _add_error(
    result: LltBuildResult,
    code: str,
    message: str,
    *,
    path: str,
    source_id: str | None = None,
    element_id: str | None = None,
) -> None:
    location: dict[str, Any] = {"path": path, "pipeline_stage": "llt"}
    if source_id:
        location["source_id"] = source_id
    if element_id:
        location["element_id"] = element_id
    result.diagnostics.append(
        Diagnostic(category="layout", code=code, severity="error", message=message, location=location)
    )
