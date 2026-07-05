"""Stage 3: Normalized document → RSM (IR-2). RFC-003 — bootstrap."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic, StageDiagnostics, StageTimer, hash_canonical
from vde.stages.base import CompilerStage, StageResult
from vde.stages.rsm.builder import build_rsm


class RsmStage(CompilerStage[dict[str, Any], dict[str, Any]]):
    name = "rsm"
    input_type = "normalized_document"
    output_type = "rsm"

    def execute(self, model: dict[str, Any]) -> StageResult[dict[str, Any]]:
        diagnostics = StageDiagnostics(stage=self.name)
        diagnostics.input_hash = hash_canonical(model)

        with StageTimer(diagnostics):
            build_result = build_rsm(model)
            if not build_result.ok or build_result.rsm is None:
                diagnostics.add(
                    Diagnostic(
                        category="style",
                        code="RSM_BUILD_FAILED",
                        severity="error",
                        message="Resolved Style Model construction failed",
                        location={"pipeline_stage": self.name},
                    )
                )
                return StageResult(output=None, diagnostics=diagnostics)

            diagnostics.output_hash = hash_canonical(build_result.rsm)
            diagnostics.stats = build_result.stats
            diagnostics.add(
                Diagnostic(
                    category="style",
                    code="RSM_BUILT",
                    severity="info",
                    message="Resolved Style Model constructed (bootstrap — empty resolved_style entries)",
                    location={"pipeline_stage": self.name},
                    details=build_result.stats,
                )
            )
            return StageResult(output=build_result.rsm, diagnostics=diagnostics)
