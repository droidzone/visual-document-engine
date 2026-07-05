"""ASCII tree rendering for LLT and RSM inspection."""

from __future__ import annotations

from typing import Any

from vde.stages.rsm.compose import CompositionContext, classify_composed_properties
from vde.stages.rsm.inheritance import format_property_path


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


def render_rsm_inheritance_tree(
    *,
    document: dict[str, Any],
    llt: dict[str, Any],
    rsm: dict[str, Any],
) -> str:
    """Render LLT tree with resolved style properties annotated local vs inherited."""
    entries = {
        entry["source_id"]: entry
        for entry in rsm.get("entries", [])
        if isinstance(entry, dict) and isinstance(entry.get("source_id"), str)
    }
    ctx = CompositionContext.from_document(document, llt)
    lines: list[str] = ["Document (RSM composition)"]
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
            _render_rsm_node(
                root,
                lines,
                prefix="",
                is_last=True,
                head=f"└── {page_label}",
                entries=entries,
                ctx=ctx,
            )
        else:
            is_last_page = page_index == len(pages) - 1
            branch = "└──" if is_last_page else "├──"
            child_prefix = "    " if is_last_page else "│   "
            lines.append(f"{branch} {page_label}")
            _render_rsm_children(
                root.get("children", []),
                lines,
                prefix=child_prefix,
                entries=entries,
                ctx=ctx,
            )
    return "\n".join(lines)


def _render_rsm_node(
    node: dict[str, Any],
    lines: list[str],
    *,
    prefix: str,
    is_last: bool,
    head: str,
    entries: dict[str, dict[str, Any]],
    ctx: CompositionContext,
) -> None:
    label = _node_label(node)
    lines.append(f"{prefix}{head} {label}")
    child_prefix = prefix + ("    " if is_last else "│   ")
    _append_style_lines(node, lines, prefix=child_prefix, entries=entries, ctx=ctx)
    _render_rsm_children(
        node.get("children", []),
        lines,
        prefix=child_prefix,
        entries=entries,
        ctx=ctx,
    )


def _render_rsm_children(
    children: list[Any],
    lines: list[str],
    *,
    prefix: str,
    entries: dict[str, dict[str, Any]],
    ctx: CompositionContext,
) -> None:
    if not isinstance(children, list):
        return
    for index, child in enumerate(children):
        if not isinstance(child, dict):
            continue
        is_last = index == len(children) - 1
        branch = "└──" if is_last else "├──"
        label = _node_label(child)
        lines.append(f"{prefix}{branch} {label}")
        child_prefix = prefix + ("    " if is_last else "│   ")
        _append_style_lines(
            child,
            lines,
            prefix=child_prefix,
            entries=entries,
            ctx=ctx,
        )
        grandchildren = child.get("children", [])
        if isinstance(grandchildren, list) and grandchildren:
            _render_rsm_children(
                grandchildren,
                lines,
                prefix=child_prefix,
                entries=entries,
                ctx=ctx,
            )


def _append_style_lines(
    node: dict[str, Any],
    lines: list[str],
    *,
    prefix: str,
    entries: dict[str, dict[str, Any]],
    ctx: CompositionContext,
) -> None:
    source_id = node.get("source_id")
    if not isinstance(source_id, str):
        return
    entry = entries.get(source_id)
    if not isinstance(entry, dict):
        return
    resolved_style = entry.get("resolved_style")
    if not isinstance(resolved_style, dict) or not resolved_style:
        return
    source_kind = node.get("node_type", entry.get("source_kind", "element"))
    if source_kind not in {"element", "container"}:
        return
    props = classify_composed_properties(source_id, source_kind, ctx, resolved_style)
    visible = [(path, value, kind) for path, value, kind in props]
    if not visible:
        return
    for index, (path, value, kind) in enumerate(visible):
        is_last = index == len(visible) - 1
        branch = "└──" if is_last else "├──"
        rendered = _format_style_value(value)
        lines.append(f"{prefix}{branch} {format_property_path(path)}: {rendered}  ← {kind}")


def _format_style_value(value: Any) -> str:
    if isinstance(value, dict):
        if "value" in value:
            return str(value["value"])
        if "token" in value:
            return f"token:{value['token']}"
    return str(value)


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
