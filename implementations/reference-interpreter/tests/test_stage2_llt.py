"""Stage 2 LLT golden and validation tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, load_json
from vde.stages.llt.builder import build_llt
from vde.stages.stage1_document import normalize_document
from vde.validators.llt_validator import validate_llt

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFORMANCE_ROOT = REPO_ROOT / "conformance" / "spec-tests"


def _discover_cases() -> list[Path]:
    return sorted(CONFORMANCE_ROOT.rglob("manifest.json"))


def _load_manifest(manifest_path: Path) -> dict:
    return json.loads(manifest_path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("manifest_path", _discover_cases(), ids=lambda p: str(p.parent.relative_to(CONFORMANCE_ROOT)))
def test_llt_conformance_case(manifest_path: Path) -> None:
    case_dir = manifest_path.parent
    manifest = _load_manifest(manifest_path)
    if manifest.get("status") == "deferred":
        pytest.skip(manifest.get("purpose", "deferred conformance case"))
    if manifest.get("expect_failure") and "llt" not in manifest.get("stages", {}):
        pytest.skip("Failure case targets a later pipeline stage")
    source = load_json(case_dir / "source.json")
    result = Compiler().compile(source, target="llt")
    all_codes = {
        issue.code
        for stage in result.report.stages
        for issue in (*stage.errors, *stage.warnings, *stage.info)
    }

    if manifest.get("expect_failure"):
        expected = set(manifest.get("expected_errors", []))
        assert result.output is None
        assert expected & all_codes, f"Expected one of {expected}, got {all_codes}"
        return

    assert result.report.ok, [e.message for stage in result.report.stages for e in stage.errors]
    assert result.output is not None

    expected_path = case_dir / manifest.get("stages", {}).get("llt", "expected_llt.json")
    assert expected_path.exists(), f"Missing golden: {expected_path}"
    expected = load_json(expected_path)
    assert canonical_bytes(result.output) == canonical_bytes(expected)


def test_llt_deterministic() -> None:
    source = load_json(CONFORMANCE_ROOT / "document" / "minimal" / "source.json")
    first = Compiler().compile(source, target="llt").output
    second = Compiler().compile(source, target="llt").output
    assert canonical_bytes(first) == canonical_bytes(second)


def test_llt_validator_duplicate_element() -> None:
    llt = {
        "llt_version": "1.0.0",
        "document_id": "550e8400-e29b-41d4-a716-446655440000",
        "pages": [
            {
                "page_id": "page_1",
                "root": {
                    "node_type": "container",
                    "source_id": "container_root",
                    "container_kind": "absolute",
                    "children": [
                        {
                            "node_type": "element",
                            "source_id": "el_a",
                            "layout_role": "absolute_child",
                            "children": [],
                        },
                        {
                            "node_type": "element",
                            "source_id": "el_a",
                            "layout_role": "absolute_child",
                            "children": [],
                        },
                    ],
                },
            }
        ],
    }
    issues = validate_llt(llt)
    assert any(issue.code == "LAYOUT_ELEMENT_DUPLICATE" for issue in issues)


def test_cli_inspect_llt() -> None:
    from vde.cli.main import main

    source = CONFORMANCE_ROOT / "document" / "minimal" / "source.json"
    exit_code = main(["inspect", str(source), "--stage", "llt"])
    assert exit_code == 0


def test_cli_compile_llt_verbose(capsys) -> None:
    from vde.cli.main import main

    source = CONFORMANCE_ROOT / "document" / "minimal" / "source.json"
    assert main(["compile", "--stage", "llt", str(source), "--verbose"]) == 0
    captured = capsys.readouterr()
    assert "input_hash" in captured.err
    assert "nodes created" in captured.err


def test_build_llt_does_not_mutate_source() -> None:
    source = load_json(CONFORMANCE_ROOT / "document" / "minimal" / "source.json")
    snapshot = json.dumps(source, sort_keys=True)
    build_llt(normalize_document(source))
    assert json.dumps(source, sort_keys=True) == snapshot


def test_conformance_case_count() -> None:
    manifests = _discover_cases()
    assert len(manifests) >= 25, f"Expected at least 25 cases, found {len(manifests)}"
