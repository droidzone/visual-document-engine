"""Verify frozen golden-v1 corpus still passes against reference interpreter."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import golden_ir_equal, load_json

REPO_ROOT = Path(__file__).resolve().parents[3]
GOLDEN_V1 = REPO_ROOT / "conformance" / "golden-v1"


def _discover_v1_cases() -> list[Path]:
    return sorted(GOLDEN_V1.rglob("manifest.json"))


@pytest.mark.parametrize("manifest_path", _discover_v1_cases(), ids=lambda p: str(p.parent.relative_to(GOLDEN_V1)))
def test_golden_v1_llt_still_valid(manifest_path: Path) -> None:
    case_dir = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("expect_failure"):
        pytest.skip("failure case — not in v1 freeze set")

    source = load_json(case_dir / "source.json")
    expected = load_json(case_dir / "expected_llt.json")
    result = Compiler().compile(source, target="llt")
    assert result.report.ok
    assert result.output is not None
    assert golden_ir_equal(result.output, expected)
