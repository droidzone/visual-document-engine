"""Verify frozen golden-rsm-v3 corpus against reference interpreter."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import canonical_bytes, load_json

REPO_ROOT = Path(__file__).resolve().parents[3]
GOLDEN = REPO_ROOT / "conformance" / "golden-rsm-v3" / "cases"


def _discover_cases() -> list[Path]:
    if not GOLDEN.exists():
        return []
    return sorted(GOLDEN.rglob("manifest.json"))


def _load_token_catalog(case_dir: Path, manifest: dict) -> dict | None:
    catalog_name = manifest.get("token_catalog")
    if not isinstance(catalog_name, str):
        return None
    catalog_path = case_dir / catalog_name
    if not catalog_path.exists():
        return None
    return json.loads(catalog_path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("manifest_path", _discover_cases(), ids=lambda p: str(p.parent.relative_to(GOLDEN)))
def test_golden_rsm_v3_case(manifest_path: Path) -> None:
    case_dir = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("status") == "deferred":
        pytest.skip(manifest.get("purpose", "deferred golden case"))
    source = load_json(case_dir / "source.json")
    token_catalog = _load_token_catalog(case_dir, manifest)
    result = Compiler().compile(source, target="rsm", token_catalog=token_catalog)

    if manifest.get("expect_failure"):
        expected = set(manifest.get("expected_errors", []))
        codes = {e.code for stage in result.report.stages for e in stage.errors}
        assert result.output is None
        assert expected & codes
        return

    assert result.report.ok
    assert result.output is not None
    expected = load_json(case_dir / manifest.get("stages", {}).get("rsm", "expected_rsm.json"))
    assert canonical_bytes(result.output) == canonical_bytes(expected)
