"""Stage 1: Document validation and normalization."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic, StageDiagnostics, StageTimer, hash_canonical
from vde.io.json_io import canonicalize
from vde.stages.base import CompilerStage, StageResult
from vde.stages.document_stats import count_document_objects
from vde.validators.rfc001 import validate_document


class DocumentStage(CompilerStage[dict[str, Any], dict[str, Any]]):
    """Document → validated + normalized document (RFC-001)."""

    name = "document"
    input_type = "document"
    output_type = "normalized_document"

    def __init__(self, *, raw_bytes: bytes | None = None) -> None:
        self._raw_bytes = raw_bytes

    def execute(self, model: dict[str, Any]) -> StageResult[dict[str, Any]]:
        diagnostics = StageDiagnostics(stage=self.name)
        diagnostics.input_hash = hash_canonical(model)

        with StageTimer(diagnostics):
            issues = validate_document(model, raw_bytes=self._raw_bytes)
            for issue in issues:
                diagnostics.add(issue)

            if not diagnostics.ok:
                return StageResult(output=None, diagnostics=diagnostics)

            normalized = normalize_document(model)
            diagnostics.output_hash = hash_canonical(normalized)
            input_counts = count_document_objects(model)
            output_counts = count_document_objects(normalized)
            diagnostics.stats = {
                "input_pages": input_counts["pages"],
                "input_containers": input_counts["containers"],
                "input_elements": input_counts["elements"],
                "output_pages": output_counts["pages"],
                "output_containers": output_counts["containers"],
                "output_elements": output_counts["elements"],
            }
            diagnostics.add(
                Diagnostic(
                    category="validation",
                    code="VALIDATION_PASSED",
                    severity="info",
                    message="Document passed RFC-001 structural validation",
                    location={"pipeline_stage": self.name},
                )
            )
            return StageResult(output=normalized, diagnostics=diagnostics)


def normalize_document(document: dict[str, Any]) -> dict[str, Any]:
    """
    Produce canonical normalized document JSON.

    Validation is separate and MUST NOT mutate input (ADR-010).
    Normalization applies RFC-001 §12 canonical key ordering and NFC strings.
    Theme/plugin defaults (RFC-007) are deferred — empty sections remain as authored.
    """
    return canonicalize(document)


def validate_only(document: dict[str, Any], *, raw_bytes: bytes | None = None) -> StageDiagnostics:
    """Validate without producing normalized output."""
    stage = DocumentStage(raw_bytes=raw_bytes)
    return stage.execute(document).diagnostics
