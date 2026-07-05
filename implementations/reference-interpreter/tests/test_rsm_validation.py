"""Stage 3.6 RSM validation unit tests."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from vde.io.json_io import load_json
from vde.validators.rsm_validator import validate_rsm
from vde.validators.style.ordering import sort_diagnostics
from vde.validators.style.semantic import validate_rsm_semantic
from vde.validators.style.structural import validate_rsm_structural

REPO_ROOT = Path(__file__).resolve().parents[3]
MINIMAL_RSM = REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "copy-inline-style" / "expected_rsm.json"


def test_validation_modules_are_independent() -> None:
    rsm = load_json(MINIMAL_RSM)
    structural = validate_rsm_structural(rsm)
    semantic = validate_rsm_semantic(rsm)
    assert not any(i.severity == "error" for i in structural)
    assert not any(i.severity == "error" for i in semantic)


def test_validation_does_not_mutate_rsm() -> None:
    rsm = load_json(MINIMAL_RSM)
    before = json.dumps(rsm, sort_keys=True)
    validate_rsm(rsm)
    assert json.dumps(rsm, sort_keys=True) == before


def test_deterministic_diagnostic_order() -> None:
    rsm = {
        "rsm_version": "1.0.0",
        "entries": [
            {
                "source_id": "el_b",
                "source_kind": "element",
                "resolved_style": {"font": {"size": {"value": "-2pt"}}},
            },
            {
                "source_id": "el_a",
                "source_kind": "element",
                "resolved_style": {"unknown_section": {"foo": {"value": "x"}}},
            },
        ],
    }
    first = validate_rsm(copy.deepcopy(rsm))
    second = validate_rsm(copy.deepcopy(rsm))
    assert [(i.code, i.location.get("element_id"), i.location.get("path")) for i in first] == [
        (i.code, i.location.get("element_id"), i.location.get("path")) for i in second
    ]
    element_ids = [i.location.get("element_id") for i in first if i.severity == "error"]
    assert element_ids == sorted(element_ids)


def test_unresolved_token_in_resolved_style() -> None:
    rsm = {
        "rsm_version": "1.0.0",
        "entries": [
            {
                "source_id": "el_token",
                "source_kind": "element",
                "resolved_style": {"font": {"family": {"token": "font.missing"}}},
            }
        ],
    }
    issues = validate_rsm(rsm)
    assert any(i.code == "STYLE_UNRESOLVED_TOKEN" for i in issues)


def test_structural_rsm_duplicate_entry() -> None:
    rsm = {
        "rsm_version": "1.0.0",
        "entries": [
            {"source_id": "el_a", "source_kind": "element", "resolved_style": {}},
            {"source_id": "el_a", "source_kind": "element", "resolved_style": {}},
        ],
    }
    issues = validate_rsm_structural(rsm)
    assert any(i.code == "STYLE-RSM-003" for i in issues)


def test_sort_diagnostics_is_stable() -> None:
    from vde.diagnostics import Diagnostic

    unsorted = [
        Diagnostic(
            category="style",
            code="STYLE_INVALID_VALUE",
            severity="error",
            message="b",
            location={"element_id": "el_z", "path": "p2"},
        ),
        Diagnostic(
            category="style",
            code="STYLE_UNKNOWN_PROPERTY",
            severity="error",
            message="a",
            location={"element_id": "el_a", "path": "p1"},
        ),
    ]
    sorted_issues = sort_diagnostics(unsorted)
    assert [i.location["element_id"] for i in sorted_issues] == ["el_a", "el_z"]
