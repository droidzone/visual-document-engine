"""Build Resolved Style Model from normalized document (Stage 3 bootstrap)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from vde.models.ir_manifest import RSM_IR_VERSION, RSM_STAGE_VERSION, build_manifest
from vde import __version__ as COMPILER_VERSION


@dataclass
class RsmBuildResult:
    rsm: dict[str, Any] | None
    diagnostics: list = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.rsm is not None


def build_rsm(document: dict[str, Any]) -> RsmBuildResult:
    """
    Stage 3 bootstrap: one empty resolved_style entry per document element.

    Attaches structure only — no inheritance, theme resolution, typography, or defaults.
    """
    elements = document.get("elements", [])
    if not isinstance(elements, list):
        return RsmBuildResult(rsm=None)

    entries: list[dict[str, Any]] = []
    for element in elements:
        if not isinstance(element, dict):
            continue
        source_id = element.get("id")
        if not isinstance(source_id, str):
            continue
        entries.append(
            {
                "source_id": source_id,
                "source_kind": "element",
                "resolved_style": {},
            }
        )

    entries.sort(key=lambda item: item["source_id"])

    manifest = build_manifest(
        ir_type="RSM",
        ir_version=RSM_IR_VERSION,
        stage_version=RSM_STAGE_VERSION,
        source_schema=str(document.get("schema_version", "1.0.0")),
        source_document=document,
        compiler_version=COMPILER_VERSION,
    )

    stats = {"entries_created": len(entries)}
    rsm = {
        "manifest": manifest,
        "rsm_version": RSM_IR_VERSION,
        "document_id": document.get("document_id"),
        "entries": entries,
    }
    return RsmBuildResult(rsm=rsm, stats=stats)
