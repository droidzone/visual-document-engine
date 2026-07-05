"""RSM conformance golden tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, load_json

REPO_ROOT = Path(__file__).resolve().parents[3]
RSM_ROOT = REPO_ROOT / "conformance" / "spec-tests" / "rsm"


def _discover_rsm_cases() -> list[Path]:
    if not RSM_ROOT.exists():
        return []
    return sorted(RSM_ROOT.rglob("manifest.json"))


def _load_token_catalog(case_dir: Path, manifest: dict) -> dict | None:
    catalog_name = manifest.get("token_catalog")
    if not isinstance(catalog_name, str):
        return None
    catalog_path = case_dir / catalog_name
    if not catalog_path.exists():
        return None
    return json.loads(catalog_path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("manifest_path", _discover_rsm_cases(), ids=lambda p: str(p.parent.relative_to(RSM_ROOT)))
def test_rsm_conformance_case(manifest_path: Path) -> None:
    case_dir = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") == "deferred":
        pytest.skip(manifest.get("purpose", "deferred conformance case"))
    source = load_json(case_dir / "source.json")
    token_catalog = _load_token_catalog(case_dir, manifest)
    result = Compiler().compile(source, target="rsm", token_catalog=token_catalog)

    if manifest.get("expect_failure"):
        expected = set(manifest.get("expected_errors", []))
        codes = {e.code for stage in result.report.stages for e in stage.errors}
        assert result.output is None
        assert expected & codes, f"Expected one of {expected}, got {codes}"
        return

    assert result.report.ok, [e.message for stage in result.report.stages for e in stage.errors]
    assert result.output is not None

    expected_path = case_dir / manifest.get("stages", {}).get("rsm", "expected_rsm.json")
    expected = load_json(expected_path)
    assert canonical_bytes(result.output) == canonical_bytes(expected)

    from vde.stages.llt.walk import count_llt_nodes

    llt_nodes = count_llt_nodes(result.artifacts["llt"])["llt_nodes"]
    rsm_nodes = next(s for s in result.report.stages if s.stage == "rsm").stats.get("output_rsm_nodes")
    assert llt_nodes == rsm_nodes
