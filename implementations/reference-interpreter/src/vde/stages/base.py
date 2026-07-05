"""Compiler stage interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, ClassVar, Generic, TypeVar

from vde.diagnostics import StageDiagnostics

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


@dataclass
class StageResult(Generic[OutputT]):
    output: OutputT | None
    diagnostics: StageDiagnostics


class CompilerStage(ABC, Generic[InputT, OutputT]):
    """Pure, deterministic, stateless compiler stage."""

    name: ClassVar[str]
    input_type: ClassVar[str]
    output_type: ClassVar[str]

    @abstractmethod
    def execute(self, model: InputT) -> StageResult[OutputT]:
        """Transform input to output. Must not mutate input."""

    def not_implemented(self) -> StageResult[OutputT]:
        diagnostics = StageDiagnostics(stage=self.name)
        from vde.diagnostics import Diagnostic

        diagnostics.add(
            Diagnostic(
                category="validation",
                code="STAGE_NOT_IMPLEMENTED",
                severity="error",
                message=f"Stage '{self.name}' is not implemented yet",
                location={"pipeline_stage": self.name},
            )
        )
        return StageResult(output=None, diagnostics=diagnostics)
