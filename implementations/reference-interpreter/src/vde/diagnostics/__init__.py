"""Pipeline diagnostics per Phase 0 error model."""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Literal

Severity = Literal["error", "warning", "info"]


@dataclass(frozen=True)
class Diagnostic:
    category: str
    code: str
    severity: Severity
    message: str
    location: dict[str, Any] = field(default_factory=dict)
    suggested_fix: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "category": self.category,
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
        }
        if self.location:
            result["location"] = self.location
        if self.suggested_fix is not None:
            result["suggested_fix"] = self.suggested_fix
        if self.details:
            result["details"] = self.details
        return result


@dataclass
class StageDiagnostics:
    stage: str
    errors: list[Diagnostic] = field(default_factory=list)
    warnings: list[Diagnostic] = field(default_factory=list)
    info: list[Diagnostic] = field(default_factory=list)
    timing_ms: float = 0.0
    input_hash: str | None = None
    output_hash: str | None = None
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors

    def add(self, diagnostic: Diagnostic) -> None:
        if diagnostic.severity == "error":
            self.errors.append(diagnostic)
        elif diagnostic.severity == "warning":
            self.warnings.append(diagnostic)
        else:
            self.info.append(diagnostic)

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "ok": self.ok,
            "errors": [d.to_dict() for d in self.errors],
            "warnings": [d.to_dict() for d in self.warnings],
            "info": [d.to_dict() for d in self.info],
            "timing_ms": round(self.timing_ms, 3),
            "input_hash": self.input_hash,
            "output_hash": self.output_hash,
            "stats": self.stats,
        }


@dataclass
class DiagnosticsReport:
    stages: list[StageDiagnostics] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(stage.ok for stage in self.stages)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.ok,
            "stages": [stage.to_dict() for stage in self.stages],
        }


class StageTimer:
    """Context manager that records elapsed milliseconds on a StageDiagnostics."""

    def __init__(self, diagnostics: StageDiagnostics) -> None:
        self._diagnostics = diagnostics
        self._start: float = 0.0

    def __enter__(self) -> StageTimer:
        self._start = time.perf_counter()
        return self

    def __exit__(self, *args: object) -> None:
        self._diagnostics.timing_ms = (time.perf_counter() - self._start) * 1000


def hash_canonical(data: Any) -> str:
    """SHA-256 hex digest of canonical JSON bytes."""
    from vde.io.json_io import canonical_bytes

    return hashlib.sha256(canonical_bytes(data)).hexdigest()
