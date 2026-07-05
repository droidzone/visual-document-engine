"""Stage 3.5 — compose style sources via frozen precedence (ordering only)."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any

from vde.stages.rsm.inheritance import (
    Path,
    ancestor_chain,
    build_llt_parent_map,
    flatten_style,
    format_property_path,
    merge_inherited_properties,
    unflatten_origins,
    unflatten_style,
)
from vde.stages.rsm.precedence import (
    COMPOSITION_MERGE_LAYERS,
    TOKEN_RESOLUTION_PASS,
    layer_display_name,
)
from vde.stages.rsm.style_catalog import (
    element_inline_style,
    index_style_catalog,
    resolve_element_style_ref,
)
from vde.stages.rsm.token_resolve import TokenResolveResult, resolve_style_tokens
from vde.tokens.catalog import TokenCatalog


@dataclass
class CompositionContext:
    style_catalog: dict[str, dict[str, Any]]
    container_styles: dict[str, dict[str, Any]]
    elements_by_id: dict[str, dict[str, Any]]
    parent_map: dict[str, str | None]

    @classmethod
    def from_document(cls, document: dict[str, Any], llt: dict[str, Any]) -> CompositionContext:
        container_styles: dict[str, dict[str, Any]] = {}
        for container in document.get("containers", []):
            if not isinstance(container, dict):
                continue
            container_id = container.get("id")
            extensions = container.get("extensions")
            if not isinstance(container_id, str) or not isinstance(extensions, dict):
                continue
            style = extensions.get("style")
            if isinstance(style, dict):
                container_styles[container_id] = copy.deepcopy(style)

        elements_by_id: dict[str, dict[str, Any]] = {}
        for element in document.get("elements", []):
            if isinstance(element, dict) and isinstance(element.get("id"), str):
                elements_by_id[element["id"]] = element

        return cls(
            style_catalog=index_style_catalog(document),
            container_styles=container_styles,
            elements_by_id=elements_by_id,
            parent_map=build_llt_parent_map(llt),
        )


@dataclass
class ComposeResult:
    resolved_style: dict[str, Any]
    style_origin: dict[str, Any] | None = None
    composition_trace: dict[str, list[str]] | None = None
    token_result: TokenResolveResult | None = None
    catalog_properties: int = 0
    inherited_properties: int = 0
    inline_properties: int = 0


def build_merge_layers(
    source_id: str,
    source_kind: str,
    ctx: CompositionContext,
) -> list[tuple[str, dict[str, Any]]]:
    """
    Build ordered merge layers per COMPOSITION_MERGE_LAYERS in precedence.py.

    Layers may be absent — composition must handle any subset correctly.
    """
    layers: list[tuple[str, dict[str, Any]]] = []

    if "catalog" in COMPOSITION_MERGE_LAYERS and source_kind == "element":
        element = ctx.elements_by_id.get(source_id)
        if isinstance(element, dict):
            ref = resolve_element_style_ref(element)
            if isinstance(ref, str):
                catalog_style = ctx.style_catalog.get(ref)
                if isinstance(catalog_style, dict) and catalog_style:
                    layers.append(("catalog", copy.deepcopy(catalog_style)))

    if "inherited" in COMPOSITION_MERGE_LAYERS:
        for ancestor_id in ancestor_chain(source_id, ctx.parent_map):
            inherited_style = ctx.container_styles.get(ancestor_id)
            if isinstance(inherited_style, dict) and inherited_style:
                layers.append((f"inherited:{ancestor_id}", copy.deepcopy(inherited_style)))

    if "inline" in COMPOSITION_MERGE_LAYERS:
        inline: dict[str, Any] = {}
        if source_kind == "element":
            element = ctx.elements_by_id.get(source_id)
            if isinstance(element, dict):
                inline = element_inline_style(element)
        elif source_kind == "container":
            inline = copy.deepcopy(ctx.container_styles.get(source_id, {}))
        if inline:
            layers.append(("inline", inline))

    return layers


def compose_node_style(
    source_id: str,
    source_kind: str,
    ctx: CompositionContext,
    *,
    token_catalog: TokenCatalog | None = None,
    debug_origins: bool = False,
    debug_composition_trace: bool = False,
    debug_token_provenance: bool = False,
    json_path_prefix: str = "$",
) -> ComposeResult:
    """Merge layers per frozen precedence, then apply token resolution pass."""
    layers = build_merge_layers(source_id, source_kind, ctx)
    if not layers:
        merged: dict[str, Any] = {}
        origin_tree = None
        trace: dict[str, list[str]] | None = {} if debug_composition_trace else None
    else:
        merged, origin_tree = merge_inherited_properties(layers)
        trace = _build_merge_trace(layers) if debug_composition_trace else None

    counts = _count_layer_wins(origin_tree)

    token_result: TokenResolveResult | None = None
    if token_catalog is not None and merged:
        token_result = resolve_style_tokens(
            merged,
            token_catalog,
            debug_provenance=debug_token_provenance,
            path_prefix=f"{json_path_prefix}.resolved_style",
        )
        merged = token_result.style
        if debug_composition_trace and trace is not None:
            _append_token_trace(trace, merged, token_result, token_catalog)

    if debug_origins and origin_tree is not None:
        normalized_origin = _normalize_origin_tree(origin_tree)
    else:
        normalized_origin = None

    return ComposeResult(
        resolved_style=merged,
        style_origin=normalized_origin,
        composition_trace=trace,
        token_result=token_result,
        catalog_properties=counts["catalog"],
        inherited_properties=counts["inherited"],
        inline_properties=counts["inline"],
    )


def classify_composed_properties(
    source_id: str,
    source_kind: str,
    ctx: CompositionContext,
    resolved_style: dict[str, Any],
) -> list[tuple[Path, Any, str]]:
    """Return (path, value, layer) for inspect — catalog / inherited / inline."""
    layers = build_merge_layers(source_id, source_kind, ctx)
    if not layers:
        return []
    _, origins = merge_inherited_properties(layers)
    origin_flat: dict[Path, str] = {}
    if origins:
        for path, val in flatten_style(origins).items():
            if isinstance(val, str):
                origin_flat[path] = val
    resolved_flat = flatten_style(resolved_style)
    rows: list[tuple[Path, Any, str]] = []
    for path in sorted(resolved_flat.keys()):
        origin = origin_flat.get(path, "")
        if origin == "catalog" or origin.startswith("catalog:"):
            kind = "catalog"
        elif origin.startswith("inherited:"):
            kind = "inherited"
        elif origin == "inline":
            kind = "inline"
        else:
            kind = "inline"
        rows.append((path, resolved_flat[path], kind))
    return rows


def _normalize_origin_tree(origin_tree: dict[str, Any]) -> dict[str, Any]:
    flat: dict[Path, str] = {}
    for path, val in flatten_style(origin_tree).items():
        if isinstance(val, str):
            if val.startswith("inherited:"):
                flat[path] = "inherited"
            elif val == "catalog" or val.startswith("catalog:"):
                flat[path] = "catalog"
            elif val == "inline":
                flat[path] = "inline"
            else:
                flat[path] = val
    return unflatten_origins(flat)


def _build_merge_trace(layers: list[tuple[str, dict[str, Any]]]) -> dict[str, list[str]]:
    """Per-property trace of merge layer contributions (pre-token)."""
    trace: dict[str, list[str]] = {}
    for layer_id, style in layers:
        display = layer_display_name(layer_id)
        for path, value in flatten_style(style).items():
            if value is None:
                continue
            key = format_property_path(path)
            trace.setdefault(key, []).append(f"{display}: {_format_leaf(value)}")
    for key in trace:
        trace[key] = _dedupe_trace_steps(trace[key])
    return dict(sorted(trace.items()))


def _append_token_trace(
    trace: dict[str, list[str]],
    resolved: dict[str, Any],
    token_result: TokenResolveResult,
    token_catalog: TokenCatalog,
) -> None:
    if token_result.provenance is None:
        return
    for path, chain in flatten_style(token_result.provenance).items():
        if not isinstance(chain, list):
            continue
        key = format_property_path(path)
        token_label = " → ".join(str(step) for step in chain)
        if token_catalog.source:
            token_label = f"{token_label} → {token_catalog.source}"
        trace.setdefault(key, []).append(f"{layer_display_name(TOKEN_RESOLUTION_PASS)}: {token_label}")


def _format_leaf(value: Any) -> str:
    if isinstance(value, dict):
        if "value" in value:
            return str(value["value"])
        if "token" in value:
            return f"token:{value['token']}"
    return str(value)


def _dedupe_trace_steps(steps: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for step in steps:
        if step not in seen:
            seen.add(step)
            out.append(step)
    return out


def _count_layer_wins(origin_tree: dict[str, Any] | None) -> dict[str, int]:
    counts = {"catalog": 0, "inherited": 0, "inline": 0}
    if not origin_tree:
        return counts
    for _path, origin in flatten_style(origin_tree).items():
        if not isinstance(origin, str):
            continue
        if origin == "catalog" or origin.startswith("catalog:"):
            counts["catalog"] += 1
        elif origin.startswith("inherited:") or origin == "inherited":
            counts["inherited"] += 1
        elif origin == "inline":
            counts["inline"] += 1
    return counts
