"""Walk Logical Layout Tree nodes."""

from __future__ import annotations

from typing import Any


def walk_llt_nodes(llt: dict[str, Any]) -> list[dict[str, str]]:
    """Return every layout node in deterministic depth-first order."""
    nodes: list[dict[str, str]] = []
    pages = llt.get("pages", [])
    if not isinstance(pages, list):
        return nodes

    for page in pages:
        if not isinstance(page, dict):
            continue
        root = page.get("root")
        if isinstance(root, dict):
            _walk_node(root, nodes)

    return nodes


def count_llt_nodes(llt: dict[str, Any]) -> dict[str, int]:
    """Count LLT nodes by kind."""
    nodes = walk_llt_nodes(llt)
    containers = sum(1 for n in nodes if n["source_kind"] == "container")
    elements = sum(1 for n in nodes if n["source_kind"] == "element")
    return {
        "llt_nodes": len(nodes),
        "llt_containers": containers,
        "llt_elements": elements,
    }


def _walk_node(node: dict[str, Any], out: list[dict[str, str]]) -> None:
    source_id = node.get("source_id")
    node_type = node.get("node_type")
    if not isinstance(source_id, str) or node_type not in {"container", "element"}:
        return
    out.append({"source_id": source_id, "source_kind": node_type})
    for child in node.get("children", []):
        if isinstance(child, dict):
            _walk_node(child, out)
