"""CLI snapshot command tests."""

from __future__ import annotations

import json
from pathlib import Path

from vde.cli.main import main

REPO_ROOT = Path(__file__).resolve().parents[3]
MINIMAL = REPO_ROOT / "conformance" / "spec-tests" / "document" / "minimal" / "source.json"


def test_cli_snapshot_writes_artifacts(tmp_path: Path) -> None:
    out = tmp_path / "snap"
    assert main(["snapshot", str(MINIMAL), "-o", str(out)]) == 0
    assert (out / "document.json").exists()
    assert (out / "normalized.json").exists()
    assert (out / "llt.json").exists()
    assert (out / "rsm.json").exists()
    assert (out / "manifest.json").exists()
    assert (out / "report.json").exists()

    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["compiler_version"]
    assert "checksums" in manifest
    assert manifest["stage_versions"]["rsm"] == "3.6.0"
