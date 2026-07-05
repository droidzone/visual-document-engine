"""Stage 4: LLT + RSM → RSMo (IR-3). RFC-004 — not implemented."""

from __future__ import annotations

from typing import Any

from vde.stages.base import CompilerStage, StageResult


class RsmoStage(CompilerStage[Any, dict[str, Any]]):
    name = "rsmo"
    input_type = "llt+rsm"
    output_type = "rsmo"

    def execute(self, model: Any) -> StageResult[dict[str, Any]]:
        return self.not_implemented()
