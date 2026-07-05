"""Stage 3: Normalized document → RSM (IR-2). RFC-003 — not implemented."""

from __future__ import annotations

from typing import Any

from vde.stages.base import CompilerStage, StageResult


class RsmStage(CompilerStage[dict[str, Any], dict[str, Any]]):
    name = "rsm"
    input_type = "normalized_document"
    output_type = "rsm"

    def execute(self, model: dict[str, Any]) -> StageResult[dict[str, Any]]:
        return self.not_implemented()
