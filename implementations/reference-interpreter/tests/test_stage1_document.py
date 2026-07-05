"""Golden and unit tests for Stage 1 (document normalization)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, canonical_dumps, load_json
from vde.stages.stage1_document import normalize_document
from vde.validators.rfc001 import validate_document

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFORMANCE_CASE = REPO_ROOT / "conformance" / "spec-tests" / "document" / "minimal"
SOURCE = CONFORMANCE_CASE / "source.json"
EXPECTED = CONFORMANCE_CASE / "expected_normalized.json"


def test_001_minimal_validate_passes() -> None:
    document = load_json(SOURCE)
    issues = validate_document(document)
    errors = [issue for issue in issues if issue.severity == "error"]
    assert errors == []


def test_001_minimal_normalize_matches_golden() -> None:
    document = load_json(SOURCE)
    result = Compiler().normalize(document)
    assert result.report.ok
    assert result.output is not None

    expected = load_json(EXPECTED)
    assert canonical_bytes(result.output) == canonical_bytes(expected)


def test_canonical_json_is_deterministic() -> None:
    document = load_json(SOURCE)
    first = canonical_dumps(normalize_document(document))
    second = canonical_dumps(normalize_document(document))
    assert first == second


def test_validate_rejects_missing_schema_version() -> None:
    document = {"document_id": "550e8400-e29b-41d4-a716-446655440000"}
    issues = validate_document(document)
    codes = {issue.code for issue in issues}
    assert "VAL-001" in codes


def test_compile_llt_produces_golden() -> None:
    document = load_json(SOURCE)
    result = Compiler().compile(document, target="llt")
    assert result.report.ok
    assert result.output is not None
    assert result.output["manifest"]["ir_type"] == "LLT"


def test_cli_validate_exit_code(tmp_path: Path) -> None:
    from vde.cli.main import main

    assert main(["validate", str(SOURCE)]) == 0


def test_cli_normalize_writes_output(tmp_path: Path) -> None:
    from vde.cli.main import main

    out = tmp_path / "normalized.json"
    assert main(["normalize", str(SOURCE), "-o", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["schema_version"] == "1.0.0"
