"""Stage 3.3 — property-level style inheritance via LLT parent chain."""

from __future__ import annotations

import copy
from typing import Any

Path = tuple[str, ...]


def build_llt_parent_map(llt: dict[str, Any]) -> dict[str, str | None]:
    """Map each LLT source_id to its parent source_id (None for page root)."""
    parent: dict[str, str | None] = {}

    def walk(node: dict[str, Any], parent_id: str | None) -> None:
        source_id = node.get("source_id")
        if not isinstance(source_id, str):
            return
        parent[source_id] = parent_id
        for child in node.get("children", []):
            if isinstance(child, dict):
                walk(child, source_id)

    for page in llt.get("pages", []):
        if not isinstance(page, dict):
            continue
        root = page.get("root")
        if isinstance(root, dict):
            walk(root, None)
    return parent


def ancestor_chain(source_id: str, parent_map: dict[str, str | None]) -> list[str]:
    """Return ancestor source_ids from root to immediate parent (deterministic)."""
    chain: list[str] = []
    current = parent_map.get(source_id)
    while current:
        chain.append(current)
        current = parent_map.get(current)
    chain.reverse()
    return chain


def is_style_leaf(value: Any) -> bool:
    if not isinstance(value, dict):
        return True
    if not value:
        return True
    return "value" in value or "token" in value


def flatten_style(style: dict[str, Any], prefix: Path = ()) -> dict[Path, Any]:
    """Flatten nested style object to property paths."""
    flat: dict[Path, Any] = {}
    if not isinstance(style, dict):
        return flat
    for key in sorted(style.keys()):
        value = style[key]
        path = prefix + (key,)
        if value is None:
            flat[path] = None
        elif isinstance(value, dict) and not is_style_leaf(value):
            flat.update(flatten_style(value, path))
        else:
            flat[path] = copy.deepcopy(value)
    return flat


def unflatten_style(flat: dict[Path, Any]) -> dict[str, Any]:
    """Rebuild nested style object from property paths."""
    result: dict[str, Any] = {}
    for path in sorted(flat.keys()):
        value = flat[path]
        cursor = result
        for part in path[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[path[-1]] = copy.deepcopy(value)
    return result


def unflatten_origins(flat: dict[Path, str]) -> dict[str, Any]:
    """Rebuild nested origin map (leaf values are origin strings)."""
    result: dict[str, Any] = {}
    for path in sorted(flat.keys()):
        origin = flat[path]
        cursor = result
        for part in path[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[path[-1]] = origin
    return result


def build_style_layers(
    source_id: str,
    source_kind: str,
    styles_by_id: dict[str, dict[str, Any]],
    parent_map: dict[str, str | None],
) -> list[tuple[str, dict[str, Any]]]:
    """
    Build ordered style layers (low → high precedence) for one LLT node.

    Stage 3.3 uses only the LLT ancestor container chain plus the node's own
    declared style. No themes, tokens, defaults, or catalogs.
    """
    layers: list[tuple[str, dict[str, Any]]] = []
    for ancestor_id in ancestor_chain(source_id, parent_map):
        style = styles_by_id.get(ancestor_id)
        if isinstance(style, dict) and style:
            layers.append((f"container:{ancestor_id}", style))
    own = styles_by_id.get(source_id)
    if isinstance(own, dict) and own:
        kind_label = "element" if source_kind == "element" else "container"
        layers.append((f"{kind_label}:{source_id}", own))
    return layers


def merge_inherited_properties(
    layers: list[tuple[str, dict[str, Any]]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """
    Merge style layers at property granularity.

    Later layers override earlier layers per property path. Explicit null removes
    a property from the merged result (RFC-003 §12 non-null wins; null blocks).
    """
    merged: dict[Path, Any] = {}
    origins: dict[Path, str] = {}
    for origin, style in layers:
        for path, value in flatten_style(style).items():
            if value is None:
                merged.pop(path, None)
                origins.pop(path, None)
            else:
                merged[path] = copy.deepcopy(value)
                origins[path] = origin
    return unflatten_style(merged), unflatten_origins(origins)


def resolve_node_style(
    source_id: str,
    source_kind: str,
    styles_by_id: dict[str, dict[str, Any]],
    parent_map: dict[str, str | None],
    *,
    debug_origins: bool = False,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Resolve inherited properties for one LLT node."""
    layers = build_style_layers(source_id, source_kind, styles_by_id, parent_map)
    if not layers:
        return {}, None
    resolved, origin_tree = merge_inherited_properties(layers)
    if debug_origins:
        return resolved, origin_tree
    return resolved, None


def count_inherited_properties(
    source_id: str,
    source_kind: str,
    styles_by_id: dict[str, dict[str, Any]],
    parent_map: dict[str, str | None],
    resolved_style: dict[str, Any],
) -> int:
    """Count properties whose winning origin is an ancestor container."""
    if not resolved_style:
        return 0
    layers = build_style_layers(source_id, source_kind, styles_by_id, parent_map)
    _, origins = merge_inherited_properties(layers)
    origin_flat = flatten_style(origins) if origins else {}
    count = 0
    for path, origin in origin_flat.items():
        if origin.startswith("container:") and origin != f"container:{source_id}":
            count += 1
    return count


def classify_resolved_properties(
    source_id: str,
    source_kind: str,
    styles_by_id: dict[str, dict[str, Any]],
    parent_map: dict[str, str | None],
    resolved_style: dict[str, Any],
) -> list[tuple[Path, Any, str]]:
    """
    Return (path, value, classification) for inspect output.

    classification is one of: local, inherited, reset
    """
    layers = build_style_layers(source_id, source_kind, styles_by_id, parent_map)
    own_style: dict[str, Any] = {}
    if layers:
        own_style = layers[-1][1]
    own_flat = flatten_style(own_style)
    resolved_flat = flatten_style(resolved_style)
    rows: list[tuple[Path, Any, str]] = []
    for path in sorted(resolved_flat.keys()):
        value = resolved_flat[path]
        if path in own_flat and own_flat[path] is None:
            continue
        if path in own_flat and own_flat[path] is not None:
            rows.append((path, value, "local"))
        else:
            rows.append((path, value, "inherited"))
    for path in sorted(own_flat.keys()):
        if own_flat[path] is None and path not in resolved_flat:
            rows.append((path, None, "reset"))
    return rows


def format_property_path(path: Path) -> str:
    return ".".join(path)
