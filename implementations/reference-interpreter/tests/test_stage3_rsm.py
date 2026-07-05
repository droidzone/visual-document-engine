"""Stage 3.3 RSM tests."""

from __future__ import annotations

from pathlib import Path

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, load_json
from vde.stages.llt.builder import build_llt
from vde.stages.llt.walk import count_llt_nodes
from vde.stages.rsm.builder import build_rsm
from vde.stages.stage1_document import normalize_document
from vde.validators.rsm_validator import validate_rsm

REPO_ROOT = Path(__file__).resolve().parents[3]
MINIMAL = REPO_ROOT / "conformance" / "spec-tests" / "document" / "minimal" / "source.json"


def test_rsm_stage_3_3_minimal() -> None:
    source = load_json(MINIMAL)
    result = Compiler().compile(source, target="rsm")
    assert result.report.ok
    assert result.output is not None
    assert result.output["manifest"]["stage_version"] == "3.6.0"

    llt = result.artifacts["llt"]
    assert len(result.output["entries"]) == count_llt_nodes(llt)["llt_nodes"]

    el_entry = next(e for e in result.output["entries"] if e["source_id"] == "el_text_1")
    assert el_entry["resolved_style"] == {}


def test_rsm_stage_3_3_deterministic() -> None:
    source = load_json(MINIMAL)
    first = Compiler().compile(source, target="rsm").output
    second = Compiler().compile(source, target="rsm").output
    assert canonical_bytes(first) == canonical_bytes(second)


def test_rsm_validate_rsm_passes() -> None:
    source = load_json(MINIMAL)
    result = Compiler().compile(source, target="rsm")
    assert result.output is not None
    issues = validate_rsm(result.output, llt=result.artifacts["llt"])
    assert not any(i.severity == "error" for i in issues)


def test_rsm_no_style_merge_between_siblings() -> None:
    """Two elements with different styles must not influence each other."""
    source = load_json(REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "copy-multi-element" / "source.json")
    rsm = Compiler().compile(source, target="rsm").output
    assert rsm is not None
    by_id = {e["source_id"]: e["resolved_style"] for e in rsm["entries"]}
    assert by_id["el_a"]["color"]["foreground"]["value"] == "#111111"
    assert by_id["el_b"]["color"]["foreground"]["value"] == "#222222"


def test_rsm_inheritance_parent_only() -> None:
    source = load_json(
        REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "inheritance" / "parent-only" / "source.json"
    )
    rsm = Compiler().compile(source, target="rsm").output
    assert rsm is not None
    el = next(e for e in rsm["entries"] if e["source_id"] == "el_child")
    assert el["resolved_style"]["font"]["size"]["value"] == "12pt"
    assert el["resolved_style"]["font"]["weight"]["value"] == "bold"
    stats = next(s for s in Compiler().compile(source, target="rsm").report.stages if s.stage == "rsm").stats
    assert stats["inherited_styles"] > 0


def test_rsm_debug_origins_not_in_default_output() -> None:
    source = load_json(
        REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "inheritance" / "parent-only" / "source.json"
    )
    default = Compiler().compile(source, target="rsm").output
    debug = Compiler().compile(source, target="rsm", debug_style_origins=True).output
    assert default is not None and debug is not None
    for entry in default["entries"]:
        assert "style_origin" not in entry
    el = next(e for e in debug["entries"] if e["source_id"] == "el_child")
    assert el.get("style_origin", {}).get("font", {}).get("size") == "inherited"


def test_rsm_container_inherits_ancestor_style() -> None:
    normalized = normalize_document(
        load_json(REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "inheritance" / "nested-containers" / "source.json")
    )
    llt = build_llt(normalized).llt
    assert llt is not None
    rsm = build_rsm(document=normalized, llt=llt).rsm
    assert rsm is not None
    inner = next(e for e in rsm["entries"] if e["source_id"] == "container_inner")
    assert inner["resolved_style"]["font"]["size"]["value"] == "13pt"


def test_rsm_token_resolution() -> None:
    source = load_json(REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "tokens" / "single-token" / "source.json")
    catalog = load_json(
        REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "tokens" / "single-token" / "token_catalog.json"
    )
    rsm = Compiler().compile(source, target="rsm", token_catalog=catalog).output
    assert rsm is not None
    el = next(e for e in rsm["entries"] if e["source_id"] == "el_token")
    assert el["resolved_style"]["font"]["family"]["value"] == "Helvetica"
    assert "token" not in str(el["resolved_style"])


def test_rsm_unknown_token_fails_without_fallback() -> None:
    source = load_json(REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "tokens" / "unknown-token" / "source.json")
    catalog = load_json(REPO_ROOT / "conformance" / "fixtures" / "token-catalogs" / "default.json")
    result = Compiler().compile(source, target="rsm", token_catalog=catalog)
    assert result.output is None
    codes = {e.code for stage in result.report.stages for e in stage.errors}
    assert "STYLE_UNKNOWN_TOKEN" in codes


def test_cli_inspect_rsm_inheritance() -> None:
    from vde.cli.main import main

    source = REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "inheritance" / "parent-only" / "source.json"
    assert main(["inspect", str(source), "--stage", "rsm"]) == 0

