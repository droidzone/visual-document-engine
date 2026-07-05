"""Stage 3 RSM bootstrap tests."""

from __future__ import annotations

from pathlib import Path

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, load_json
from vde.stages.rsm.builder import build_rsm
from vde.stages.stage1_document import normalize_document

REPO_ROOT = Path(__file__).resolve().parents[3]
MINIMAL = REPO_ROOT / "conformance" / "spec-tests" / "document" / "minimal" / "source.json"


def test_rsm_bootstrap_minimal() -> None:
    source = load_json(MINIMAL)
    result = Compiler().compile(source, target="rsm")
    assert result.report.ok, [e.message for stage in result.report.stages for e in stage.errors]
    assert result.output is not None
    assert result.output["manifest"]["ir_type"] == "RSM"
    assert result.output["manifest"]["stage_version"] == "3.0.0"
    entries = result.output["entries"]
    assert len(entries) == 1
    assert entries[0]["source_id"] == "el_text_1"
    assert entries[0]["resolved_style"] == {}


def test_rsm_bootstrap_deterministic() -> None:
    source = load_json(MINIMAL)
    first = Compiler().compile(source, target="rsm").output
    second = Compiler().compile(source, target="rsm").output
    assert canonical_bytes(first) == canonical_bytes(second)


def test_rsm_one_entry_per_element() -> None:
    source = load_json(REPO_ROOT / "conformance" / "spec-tests" / "document" / "multi-page" / "source.json")
    normalized = normalize_document(source)
    rsm = build_rsm(normalized).rsm
    assert rsm is not None
    assert len(rsm["entries"]) == 2
    ids = {entry["source_id"] for entry in rsm["entries"]}
    assert ids == {"el_p1", "el_p2"}


def test_rsm_does_not_require_llt_fields() -> None:
    """RSM bootstrap reads normalized document only — no style computation."""
    normalized = normalize_document(load_json(MINIMAL))
    rsm = build_rsm(normalized).rsm
    assert rsm is not None
    for entry in rsm["entries"]:
        assert entry["source_kind"] == "element"
        assert entry["resolved_style"] == {}
