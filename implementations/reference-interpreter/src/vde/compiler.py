"""Sequential VDE compiler pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from vde.diagnostics import DiagnosticsReport
from vde.stages.stage1_document import DocumentStage
from vde.stages.stage2_llt import LltStage
from vde.stages.stage3_rsm import RsmStage
from vde.stages.stage4_rsmo import RsmoStage
from vde.stages.stage5_rcm import RcmStage
from vde.stages.stage6_rgm import RgmStage
from vde.stages.stage7_rm import RmStage

StageName = Literal["document", "llt", "rsm", "rsmo", "rcm", "rgm", "rm"]

STAGE_ORDER: tuple[StageName, ...] = (
    "document",
    "llt",
    "rsm",
    "rsmo",
    "rcm",
    "rgm",
    "rm",
)


@dataclass
class CompileResult:
    stage: StageName
    output: Any | None
    report: DiagnosticsReport = field(default_factory=DiagnosticsReport)
    artifacts: dict[str, Any] = field(default_factory=dict)


class Compiler:
    """Runs compiler stages sequentially — never skips intermediate IRs."""

    def __init__(self, *, raw_bytes: bytes | None = None) -> None:
        self._raw_bytes = raw_bytes
        self._document_stage = DocumentStage(raw_bytes=raw_bytes)
        self._llt_stage = LltStage()
        self._rsm_stage = RsmStage()
        self._rsmo_stage = RsmoStage()
        self._rcm_stage = RcmStage()
        self._rgm_stage = RgmStage()
        self._rm_stage = RmStage()

    def validate(self, document: dict[str, Any]) -> DiagnosticsReport:
        result = self._document_stage.execute(document)
        report = DiagnosticsReport(stages=[result.diagnostics])
        return report

    def normalize(self, document: dict[str, Any]) -> CompileResult:
        result = self._document_stage.execute(document)
        report = DiagnosticsReport(stages=[result.diagnostics])
        return CompileResult(stage="document", output=result.output, report=report)

    def compile(
        self,
        document: dict[str, Any],
        *,
        target: StageName,
        debug_style_origins: bool = False,
        debug_token_provenance: bool = False,
        debug_composition_trace: bool = False,
        token_catalog: dict[str, Any] | None = None,
    ) -> CompileResult:
        if target not in STAGE_ORDER:
            raise ValueError(f"Unknown stage: {target}")

        report = DiagnosticsReport()
        artifacts: dict[str, Any] = {"document": document}

        doc_result = self._document_stage.execute(document)
        report.stages.append(doc_result.diagnostics)
        if not doc_result.diagnostics.ok or doc_result.output is None:
            return CompileResult(stage="document", output=None, report=report, artifacts=artifacts)

        normalized = doc_result.output
        artifacts["normalized_document"] = normalized

        if target == "document":
            return CompileResult(stage="document", output=normalized, report=report, artifacts=artifacts)

        # Stage 2: LLT (requires normalized document)
        llt_result = self._llt_stage.execute(normalized)
        report.stages.append(llt_result.diagnostics)
        if target == "llt":
            return CompileResult(
                stage="llt",
                output=llt_result.output,
                report=report,
                artifacts=artifacts,
            )
        if not llt_result.diagnostics.ok:
            return CompileResult(stage="llt", output=None, report=report, artifacts=artifacts)
        artifacts["llt"] = llt_result.output

        # Stage 3: RSM (requires LLT)
        rsm_result = self._rsm_stage.execute(
            {
                "document": normalized,
                "llt": llt_result.output,
                "debug_style_origins": debug_style_origins,
                "debug_token_provenance": debug_token_provenance,
                "debug_composition_trace": debug_composition_trace,
                "token_catalog": token_catalog,
            }
        )
        report.stages.append(rsm_result.diagnostics)
        if target == "rsm":
            return CompileResult(stage="rsm", output=rsm_result.output, report=report, artifacts=artifacts)
        if not rsm_result.diagnostics.ok:
            return CompileResult(stage="rsm", output=None, report=report, artifacts=artifacts)
        artifacts["rsm"] = rsm_result.output

        # Stage 4: RSMo
        rsmo_result = self._rsmo_stage.execute({"llt": artifacts["llt"], "rsm": artifacts["rsm"]})
        report.stages.append(rsmo_result.diagnostics)
        if target == "rsmo":
            return CompileResult(stage="rsmo", output=rsmo_result.output, report=report, artifacts=artifacts)
        if not rsmo_result.diagnostics.ok:
            return CompileResult(stage="rsmo", output=None, report=report, artifacts=artifacts)
        artifacts["rsmo"] = rsmo_result.output

        # Stage 5: RCM
        rcm_input = {
            "llt": artifacts["llt"],
            "rsm": artifacts["rsm"],
            "rsmo": artifacts["rsmo"],
            "document": normalized,
        }
        rcm_result = self._rcm_stage.execute(rcm_input)
        report.stages.append(rcm_result.diagnostics)
        if target == "rcm":
            return CompileResult(stage="rcm", output=rcm_result.output, report=report, artifacts=artifacts)
        if not rcm_result.diagnostics.ok:
            return CompileResult(stage="rcm", output=None, report=report, artifacts=artifacts)
        artifacts["rcm"] = rcm_result.output

        # Stage 6: RGM
        rgm_input = {
            "llt": artifacts["llt"],
            "rsm": artifacts["rsm"],
            "rsmo": artifacts["rsmo"],
            "rcm": artifacts["rcm"],
        }
        rgm_result = self._rgm_stage.execute(rgm_input)
        report.stages.append(rgm_result.diagnostics)
        if target == "rgm":
            return CompileResult(stage="rgm", output=rgm_result.output, report=report, artifacts=artifacts)
        if not rgm_result.diagnostics.ok:
            return CompileResult(stage="rgm", output=None, report=report, artifacts=artifacts)
        artifacts["rgm"] = rgm_result.output

        # Stage 7: RM
        rm_input = {**rgm_input, "rgm": artifacts["rgm"]}
        rm_result = self._rm_stage.execute(rm_input)
        report.stages.append(rm_result.diagnostics)
        return CompileResult(stage="rm", output=rm_result.output, report=report, artifacts=artifacts)
