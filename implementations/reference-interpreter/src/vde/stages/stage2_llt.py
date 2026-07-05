"""Stage 2: Normalized document → LLT (IR-1). RFC-002."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic, StageDiagnostics, StageTimer, hash_canonical
from vde.stages.base import CompilerStage, StageResult
from vde.stages.document_stats import count_document_objects
from vde.stages.llt.builder import build_llt
from vde.validators.llt_validator import validate_llt


class LltStage(CompilerStage[dict[str, Any], dict[str, Any]]):
    name = "llt"
    input_type = "normalized_document"
    output_type = "llt"

    def execute(self, model: dict[str, Any]) -> StageResult[dict[str, Any]]:
        diagnostics = StageDiagnostics(stage=self.name)
        diagnostics.input_hash = hash_canonical(model)

        with StageTimer(diagnostics):
            build_result = build_llt(model)
            for issue in build_result.diagnostics:
                diagnostics.add(issue)

            if not build_result.ok or build_result.llt is None:
                return StageResult(output=None, diagnostics=diagnostics)

            post_issues = validate_llt(build_result.llt, source_document=model)
            for issue in post_issues:
                diagnostics.add(issue)

            if not diagnostics.ok:
                return StageResult(output=None, diagnostics=diagnostics)

            diagnostics.output_hash = hash_canonical(build_result.llt)
            input_counts = count_document_objects(model)
            diagnostics.stats = {
                **build_result.stats,
                "input_pages": input_counts["pages"],
                "input_containers": input_counts["containers"],
                "input_elements": input_counts["elements"],
                "output_llt_nodes": build_result.stats.get("nodes_created", 0),
            }
            diagnostics.add(
                Diagnostic(
                    category="layout",
                    code="LLT_BUILT",
                    severity="info",
                    message="Logical Layout Tree constructed",
                    location={"pipeline_stage": self.name},
                    details=build_result.stats,
                )
            )
            return StageResult(output=build_result.llt, diagnostics=diagnostics)
