"""Cross-IR contract: LLT (IR-1) → RSM (IR-2)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.compiler import Compiler
from vde.io.json_io import load_json
from vde.stages.llt.walk import count_llt_nodes, walk_llt_nodes

from tests.contracts.helpers import REPO_ROOT, discover_document_sources, llt_node_keys, rsm_entry_keys


def _discover_rsm_sources() -> list[Path]:
    """Documents that compile to RSM (includes token-catalog cases)."""
    roots = [
        REPO_ROOT / "conformance" / "golden-rsm-v3" / "cases",
        REPO_ROOT / "conformance" / "spec-tests" / "rsm",
    ]
    seen: set[Path] = set()
    sources: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("source.json")):
            resolved = path.resolve()
            if resolved in seen:
                continue
            manifest = path.parent / "manifest.json"
            if manifest.exists():
                import json as json_mod

                data = json_mod.loads(manifest.read_text(encoding="utf-8"))
                if data.get("expect_failure") or data.get("status") == "deferred":
                    continue
            seen.add(resolved)
            sources.append(path)
    return sources


def _load_token_catalog(case_dir: Path) -> dict | None:
    manifest_path = case_dir / "manifest.json"
    if not manifest_path.exists():
        return None
    import json as json_mod

    manifest = json_mod.loads(manifest_path.read_text(encoding="utf-8"))
    catalog_name = manifest.get("token_catalog")
    if not isinstance(catalog_name, str):
        return None
    catalog_path = case_dir / catalog_name
    if not catalog_path.exists():
        return None
    return json_mod.loads(catalog_path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("source_path", _discover_rsm_sources(), ids=lambda p: str(p.relative_to(p.parents[2])))
def test_llt_to_rsm_referential_integrity(source_path: Path) -> None:
    document = load_json(source_path)
    token_catalog = _load_token_catalog(source_path.parent)
    result = Compiler().compile(document, target="rsm", token_catalog=token_catalog)
    assert result.report.ok, [e.message for s in result.report.stages for e in s.errors]
    assert result.output is not None

    llt = result.artifacts["llt"]
    rsm = result.output
    llt_keys = llt_node_keys(llt)
    rsm_keys = rsm_entry_keys(rsm)

    assert rsm.get("document_id") == llt.get("document_id")
    assert len(rsm_keys) == len(llt_keys)
    assert rsm_keys == llt_keys

    stats = next(s for s in result.report.stages if s.stage == "rsm").stats
    assert stats["output_rsm_nodes"] == count_llt_nodes(llt)["llt_nodes"]

    for node in walk_llt_nodes(llt):
        source_id = node["source_id"]
        matching = [
            e
            for e in rsm["entries"]
            if isinstance(e, dict) and e.get("source_id") == source_id
        ]
        assert len(matching) == 1
        assert matching[0]["source_kind"] == node["source_kind"]


@pytest.mark.parametrize("source_path", discover_document_sources(), ids=lambda p: str(p.parent.name))
def test_llt_compile_does_not_mutate_normalized_document(source_path) -> None:
    document = load_json(source_path)
    norm = Compiler().normalize(document)
    assert norm.output is not None
    normalized = norm.output
    before = json.dumps(normalized, sort_keys=True)
    Compiler().compile(document, target="llt")
    assert json.dumps(normalized, sort_keys=True) == before


def test_rsm_stage_does_not_mutate_llt() -> None:
    from copy import deepcopy

    from vde.stages.llt.builder import build_llt
    from vde.stages.stage1_document import normalize_document
    from vde.stages.stage3_rsm import RsmStage
    from tests.contracts.helpers import REPO_ROOT

    source = REPO_ROOT / "conformance" / "spec-tests" / "rsm" / "copy-inline-style" / "source.json"
    document = load_json(source)
    normalized = normalize_document(document)
    build_result = build_llt(normalized)
    assert build_result.llt is not None
    before = json.dumps(build_result.llt, sort_keys=True)
    llt_copy = deepcopy(build_result.llt)

    RsmStage().execute({"document": normalized, "llt": llt_copy})
    assert json.dumps(llt_copy, sort_keys=True) == before
