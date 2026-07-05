"""Stage 7: IR-1…5 → Render Model (IR-6). RFC-006 — not implemented."""

from __future__ import annotations

from typing import Any

from vde.stages.base import CompilerStage, StageResult


class RmStage(CompilerStage[Any, dict[str, Any]]):
    name = "rm"
    input_type = "llt+rsm+rsmo+rcm+rgm"
    output_type = "render_model"

    def execute(self, model: Any) -> StageResult[dict[str, Any]]:
        return self.not_implemented()
