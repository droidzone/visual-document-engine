"""Post-build RSM validation — delegates to Stage 3.6 style validators."""

from __future__ import annotations

from typing import Any

from vde.diagnostics import Diagnostic
from vde.validators.style import validate_resolved_rsm


def validate_rsm(rsm: dict[str, Any], *, llt: dict[str, Any] | None = None) -> list[Diagnostic]:
    """Validate constructed RSM without mutating it."""
    return validate_resolved_rsm(rsm, llt=llt)
