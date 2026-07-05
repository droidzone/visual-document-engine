"""Stage 3.6 — validate completed RSM (structural + semantic)."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic
from vde.stages.llt.walk import walk_llt_nodes
from vde.validators.style.ordering import sort_diagnostics
from vde.validators.style.semantic import validate_rsm_semantic
from vde.validators.style.structural import validate_rsm_structural


def validate_resolved_rsm(rsm: dict[str, Any], *, llt: dict[str, Any] | None = None) -> list[Diagnostic]:
    """
    Stage 3.6 entry point: validate the fully resolved RSM.

    Never mutates RSM. Diagnostics returned in deterministic order.
    """
    diagnostics: list[Diagnostic] = []
    diagnostics.extend(validate_rsm_structural(rsm))
    diagnostics.extend(validate_rsm_semantic(rsm))
    if llt is not None:
        diagnostics.extend(_validate_llt_parity(rsm, llt))
    return sort_diagnostics(diagnostics)


def _validate_llt_parity(rsm: dict[str, Any], llt: dict[str, Any]) -> list[Diagnostic]:
    """STYLE-RSM-005/006 — frozen from Stage 3.1; uses LLT ids only for parity check."""
    diagnostics: list[Diagnostic] = []
    entries = rsm.get("entries")
    if not isinstance(entries, list):
        return diagnostics

    llt_nodes = sorted(walk_llt_nodes(llt), key=lambda n: (n["source_id"], n["source_kind"]))
    rsm_nodes = sorted(
        [
            (e.get("source_id"), e.get("source_kind"))
            for e in entries
            if isinstance(e, dict) and isinstance(e.get("source_id"), str)
        ],
        key=lambda item: (str(item[0]), str(item[1])),
    )
    llt_set = {(n["source_id"], n["source_kind"]) for n in llt_nodes}
    rsm_set = set(rsm_nodes)

    for node in llt_nodes:
        source_id = node["source_id"]
        if (source_id, node["source_kind"]) not in rsm_set:
            diagnostics.append(
                Diagnostic(
                    category="style",
                    code="STYLE-RSM-005",
                    severity="error",
                    message=f"LLT node '{source_id}' missing from RSM",
                    location={
                        "path": "$.entries",
                        "pipeline_stage": "rsm",
                        "validation_category": "structural",
                        "element_id": source_id,
                        "source_id": source_id,
                    },
                )
            )

    for source_id, source_kind in sorted(rsm_set, key=lambda x: (str(x[0]), str(x[1]))):
        if (source_id, source_kind) not in llt_set:
            diagnostics.append(
                Diagnostic(
                    category="style",
                    code="STYLE-RSM-006",
                    severity="error",
                    message=f"RSM entry '{source_id}' has no LLT node",
                    location={
                        "path": "$.entries",
                        "pipeline_stage": "rsm",
                        "validation_category": "structural",
                        "element_id": source_id if isinstance(source_id, str) else None,
                        "source_id": source_id,
                    },
                )
            )

    return diagnostics
