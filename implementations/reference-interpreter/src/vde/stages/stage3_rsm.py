"""Stage 3: LLT + normalized document → RSM (IR-2). RFC-003 — Stage 3.6."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic, StageDiagnostics, StageTimer, hash_canonical
from vde.stages.base import CompilerStage, StageResult
from vde.stages.rsm.builder import build_rsm
from vde.tokens.catalog import TokenCatalog
from vde.validators.rsm_validator import validate_rsm


class RsmStage(CompilerStage[dict[str, Any], dict[str, Any]]):
    name = "rsm"
    input_type = "llt_and_document"
    output_type = "rsm"

    def execute(self, model: dict[str, Any]) -> StageResult[dict[str, Any]]:
        diagnostics = StageDiagnostics(stage=self.name)
        document = model.get("document")
        llt = model.get("llt")
        debug_style_origins = bool(model.get("debug_style_origins"))
        debug_token_provenance = bool(model.get("debug_token_provenance"))
        debug_composition_trace = bool(model.get("debug_composition_trace"))
        token_catalog = model.get("token_catalog")
        if token_catalog is not None and not isinstance(token_catalog, TokenCatalog):
            token_catalog = TokenCatalog.from_dict(token_catalog)

        if not isinstance(document, dict) or not isinstance(llt, dict):
            diagnostics.add(
                Diagnostic(
                    category="style",
                    code="RSM_BUILD_FAILED",
                    severity="error",
                    message="RSM stage requires normalized document and LLT",
                    location={"pipeline_stage": self.name},
                )
            )
            return StageResult(output=None, diagnostics=diagnostics)

        hash_input: dict[str, Any] = {"document": document, "llt": llt}
        if token_catalog is not None:
            hash_input["token_catalog_id"] = token_catalog.catalog_id
        diagnostics.input_hash = hash_canonical(hash_input)

        with StageTimer(diagnostics):
            build_result = build_rsm(
                document=document,
                llt=llt,
                token_catalog=token_catalog,
                debug_style_origins=debug_style_origins,
                debug_token_provenance=debug_token_provenance,
                debug_composition_trace=debug_composition_trace,
            )
            for issue in build_result.diagnostics:
                diagnostics.add(issue)

            if not build_result.ok or build_result.rsm is None:
                if not any(d.code == "RSM_BUILD_FAILED" for d in diagnostics.errors):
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

            for issue in validate_rsm(build_result.rsm, llt=llt):
                diagnostics.add(issue)

            if not diagnostics.ok:
                return StageResult(output=None, diagnostics=diagnostics)

            diagnostics.output_hash = hash_canonical(build_result.rsm)
            diagnostics.stats = build_result.stats
            if build_result.composition_traces is not None:
                diagnostics.stats["composition_trace"] = build_result.composition_traces
            diagnostics.add(
                Diagnostic(
                    category="style",
                    code="RSM_BUILT",
                    severity="info",
                    message="Resolved Style Model constructed (Stage 3.6 — resolved style validation)",
                    location={"pipeline_stage": self.name},
                    details=build_result.stats,
                )
            )
            return StageResult(output=build_result.rsm, diagnostics=diagnostics)
