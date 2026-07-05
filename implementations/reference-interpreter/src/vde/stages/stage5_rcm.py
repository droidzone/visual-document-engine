"""Stage 5: IR-1…3 + document → RCM (IR-4). RFC-005 — not implemented."""

from __future__ import annotations

from typing import Any

from vde.stages.base import CompilerStage, StageResult


class RcmStage(CompilerStage[Any, dict[str, Any]]):
    name = "rcm"
    input_type = "llt+rsm+rsmo+document"
    output_type = "rcm"

    def execute(self, model: Any) -> StageResult[dict[str, Any]]:
        return self.not_implemented()
