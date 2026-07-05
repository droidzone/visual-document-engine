"""Deterministic diagnostic ordering for Stage 3.6 validation."""

from __future__ import annotations

from vde.diagnostics import Diagnostic


def sort_diagnostics(diagnostics: list[Diagnostic]) -> list[Diagnostic]:
    """Sort by node id, property path, then code — never dict iteration order."""
    return sorted(diagnostics, key=_diagnostic_sort_key)


def _diagnostic_sort_key(diag: Diagnostic) -> tuple[str, str, str, str]:
    location = diag.location
    element_id = str(location.get("element_id") or location.get("source_id") or "")
    path = str(location.get("path") or "")
    return (element_id, path, diag.code, diag.message)
