"""ASCII tree rendering for LLT inspection."""

from __future__ import annotations

from typing import Any


def render_llt_tree(llt: dict[str, Any]) -> str:
    lines: list[str] = ["Document"]
    pages = llt.get("pages", [])
    if not isinstance(pages, list):
        return "Document\n  (invalid LLT: pages missing)"

    for page_index, page in enumerate(pages):
        if not isinstance(page, dict):
            continue
        page_label = page.get("page_id", f"Page {page_index + 1}")
        root = page.get("root")
        if not isinstance(root, dict):
            lines.append(f"└── {page_label} (missing root)")
            continue
        if len(pages) == 1:
            _render_node(root, lines, prefix="", is_last=True, head=f"└── {page_label}")
        else:
            is_last_page = page_index == len(pages) - 1
            branch = "└──" if is_last_page else "├──"
            child_prefix = "    " if is_last_page else "│   "
            lines.append(f"{branch} {page_label}")
            _render_children(root.get("children", []), lines, prefix=child_prefix)
    return "\n".join(lines)


def _render_node(node: dict[str, Any], lines: list[str], *, prefix: str, is_last: bool, head: str) -> None:
    label = _node_label(node)
    lines.append(f"{prefix}{head} {label}")
    child_prefix = prefix + ("    " if is_last else "│   ")
    _render_children(node.get("children", []), lines, prefix=child_prefix)


def _render_children(children: list[Any], lines: list[str], *, prefix: str) -> None:
    if not isinstance(children, list):
        return
    for index, child in enumerate(children):
        if not isinstance(child, dict):
            continue
        is_last = index == len(children) - 1
        branch = "└──" if is_last else "├──"
        label = _node_label(child)
        lines.append(f"{prefix}{branch} {label}")
        grandchildren = child.get("children", [])
        if isinstance(grandchildren, list) and grandchildren:
            child_prefix = prefix + ("    " if is_last else "│   ")
            _render_children(grandchildren, lines, prefix=child_prefix)


def _node_label(node: dict[str, Any]) -> str:
    node_type = node.get("node_type")
    source_id = node.get("source_id", "?")
    if node_type == "container":
        kind = node.get("container_kind", "container")
        layer = node.get("overlay_layer")
        if kind == "overlay" and layer:
            return f"{layer.title()} [{source_id}]"
        return f"{kind.title()} [{source_id}]"
    if node_type == "element":
        role = node.get("layout_role", "element")
        return f"Element [{source_id}] ({role})"
    return str(source_id)
