"""Stage 6: IR-1…4 → RGM (IR-5). Not implemented."""

from __future__ import annotations

from typing import Any

from vde.stages.base import CompilerStage, StageResult


class RgmStage(CompilerStage[Any, dict[str, Any]]):
    name = "rgm"
    input_type = "llt+rsm+rsmo+rcm"
    output_type = "rgm"

    def execute(self, model: Any) -> StageResult[dict[str, Any]]:
        return self.not_implemented()
