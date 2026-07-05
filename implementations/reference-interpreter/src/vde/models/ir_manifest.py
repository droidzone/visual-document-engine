"""IR manifest header for debugging, reproducibility, and tooling."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import hash_canonical

GENERATED_BY = "reference-interpreter"
LLT_IR_VERSION = "1.0.0"
LLT_STAGE_VERSION = "2.0.0"
RSM_IR_VERSION = "1.0.0"
RSM_STAGE_VERSION = "3.0.0"
SPECIFICATION_VERSION = "1.0"


def build_manifest(
    *,
    ir_type: str,
    ir_version: str,
    stage_version: str,
    source_schema: str,
    source_document: dict[str, Any],
    compiler_version: str,
) -> dict[str, Any]:
    """
    Deterministic IR manifest. generated_at is null to preserve byte-identical golden output.
    """
    return {
        "ir_type": ir_type,
        "ir_version": ir_version,
        "stage_version": stage_version,
        "generated_by": GENERATED_BY,
        "source_schema": source_schema,
        "compiler_version": compiler_version,
        "specification_version": SPECIFICATION_VERSION,
        "checksum": hash_canonical(source_document),
        "generated_at": None,
    }
