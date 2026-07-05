"""Build Resolved Style Model — Stage 3.5: composition + token resolution."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from vde.diagnostics import Diagnostic
from vde.models.ir_manifest import RSM_IR_VERSION, RSM_STAGE_VERSION, build_manifest
from vde.stages.llt.walk import count_llt_nodes, walk_llt_nodes
from vde.stages.rsm.compose import CompositionContext, build_merge_layers, compose_node_style
from vde.stages.rsm.style_copy import count_entries_token_references, count_inline_styles
from vde.stages.rsm.token_resolve import collect_token_references
from vde.tokens.catalog import TokenCatalog
from vde import __version__ as COMPILER_VERSION


@dataclass
class RsmBuildResult:
    rsm: dict[str, Any] | None
    diagnostics: list[Diagnostic] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)
    composition_traces: dict[str, dict[str, list[str]]] | None = None

    @property
    def ok(self) -> bool:
        return self.rsm is not None and not any(d.severity == "error" for d in self.diagnostics)


def build_rsm(
    *,
    document: dict[str, Any],
    llt: dict[str, Any],
    token_catalog: TokenCatalog | None = None,
    debug_style_origins: bool = False,
    debug_token_provenance: bool = False,
    debug_composition_trace: bool = False,
) -> RsmBuildResult:
    """
    Stage 3.5: compose catalog → inherited → inline, then token resolution.

    Composition performs ordering only — no STYLE_* validation (Stage 3.6).
    """
    diagnostics: list[Diagnostic] = []
    if not isinstance(llt, dict):
        return RsmBuildResult(rsm=None, diagnostics=diagnostics)

    llt_nodes = walk_llt_nodes(llt)
    if not llt_nodes:
        return RsmBuildResult(rsm=None, diagnostics=diagnostics)

    if token_catalog is not None:
        diagnostics.extend(token_catalog.validate())
        if any(d.severity == "error" for d in diagnostics):
            return RsmBuildResult(rsm=None, diagnostics=diagnostics)

    ctx = CompositionContext.from_document(document, llt)

    entries: list[dict[str, Any]] = []
    composition_traces: dict[str, dict[str, list[str]]] = {}
    total_inherited = 0
    total_catalog = 0
    total_inline_props = 0
    total_tokens_resolved = 0

    for node in llt_nodes:
        source_id = node["source_id"]
        source_kind = node["source_kind"]

        compose_result = compose_node_style(
            source_id,
            source_kind,
            ctx,
            token_catalog=token_catalog,
            debug_origins=debug_style_origins,
            debug_composition_trace=debug_composition_trace,
            debug_token_provenance=debug_token_provenance,
            json_path_prefix=f"$.entries[?(@.source_id=='{source_id}')]",
        )

        entry: dict[str, Any] = {
            "source_id": source_id,
            "source_kind": source_kind,
            "resolved_style": compose_result.resolved_style,
        }
        if debug_style_origins and compose_result.style_origin is not None:
            entry["style_origin"] = compose_result.style_origin
        if debug_token_provenance and compose_result.token_result and compose_result.token_result.provenance:
            entry["token_provenance"] = compose_result.token_result.provenance

        if compose_result.token_result is not None:
            diagnostics.extend(compose_result.token_result.diagnostics)
            total_tokens_resolved += compose_result.token_result.tokens_resolved
        else:
            pending_tokens = collect_token_references(compose_result.resolved_style)
            if pending_tokens and token_catalog is None:
                for token_name in sorted(pending_tokens):
                    diagnostics.append(
                        Diagnostic(
                            category="style",
                            code="STYLE_UNKNOWN_TOKEN",
                            severity="error",
                            message=f"Unknown style token '{token_name}' (no token catalog supplied)",
                            location={
                                "path": f"$.entries[?(@.source_id=='{source_id}')].resolved_style",
                                "pipeline_stage": "rsm",
                                "element_id": source_id,
                            },
                        )
                    )

        if debug_composition_trace and compose_result.composition_trace is not None:
            composition_traces[source_id] = compose_result.composition_trace

        entries.append(entry)
        total_inherited += compose_result.inherited_properties
        total_catalog += compose_result.catalog_properties
        total_inline_props += compose_result.inline_properties

    if any(d.severity == "error" for d in diagnostics):
        return RsmBuildResult(rsm=None, diagnostics=diagnostics)

    entries.sort(key=lambda item: item["source_id"])

    llt_counts = count_llt_nodes(llt)
    inline_styles = sum(
        1
        for node in llt_nodes
        if any(layer[0] == "inline" for layer in build_merge_layers(node["source_id"], node["source_kind"], ctx))
    )
    resolved_count = count_inline_styles(entries)
    stats = {
        "input_llt_nodes": llt_counts["llt_nodes"],
        "output_rsm_nodes": len(entries),
        "resolved_styles": resolved_count,
        "catalog_properties": total_catalog,
        "inherited_styles": total_inherited,
        "inline_properties": total_inline_props,
        "tokens_resolved": total_tokens_resolved,
        "token_references": count_entries_token_references(entries),
        "inline_styles": inline_styles,
    }

    manifest = build_manifest(
        ir_type="RSM",
        ir_version=RSM_IR_VERSION,
        stage_version=RSM_STAGE_VERSION,
        source_schema=str(document.get("schema_version", "1.0.0")),
        source_document=document,
        compiler_version=COMPILER_VERSION,
    )

    rsm = {
        "manifest": manifest,
        "rsm_version": RSM_IR_VERSION,
        "document_id": document.get("document_id"),
        "entries": entries,
    }
    traces = composition_traces if debug_composition_trace and composition_traces else None
    return RsmBuildResult(rsm=rsm, diagnostics=diagnostics, stats=stats, composition_traces=traces)
