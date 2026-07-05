"""Cross-IR contract: normalized document → LLT (IR-1)."""

from __future__ import annotations

import json

import pytest

from vde.compiler import Compiler
from vde.io.json_io import load_json
from vde.stages.llt.walk import count_llt_nodes, walk_llt_nodes

from tests.contracts.helpers import (
    discover_document_sources,
    document_object_ids,
    llt_node_keys,
    reachable_container_ids,
)


@pytest.mark.parametrize("source_path", discover_document_sources(), ids=lambda p: str(p.parent.name))
def test_document_to_llt_referential_integrity(source_path) -> None:
    document = load_json(source_path)
    result = Compiler().compile(document, target="llt")
    assert result.report.ok, [e.message for s in result.report.stages for e in s.errors]
    assert result.output is not None

    llt = result.output
    normalized = result.artifacts.get("normalized_document")
    assert normalized is not None

    container_ids, element_ids, doc_id = document_object_ids(normalized)
    llt_keys = llt_node_keys(llt)
    llt_ids = {source_id for source_id, _ in llt_keys}

    assert llt.get("document_id") == doc_id
    assert len(llt_keys) == count_llt_nodes(llt)["llt_nodes"]

    # Every document element appears exactly once in LLT.
    llt_elements = {sid for sid, kind in llt_keys if kind == "element"}
    assert llt_elements == element_ids

    # Every reachable container appears in LLT; no orphan LLT ids.
    reachable = reachable_container_ids(normalized)
    llt_containers = {sid for sid, kind in llt_keys if kind == "container"}
    assert llt_containers == reachable
    assert llt_ids <= (container_ids | element_ids)

    # source_id equals document object id (identity preservation).
    for node in walk_llt_nodes(llt):
        assert node["source_id"] in container_ids | element_ids


@pytest.mark.parametrize("source_path", discover_document_sources(), ids=lambda p: str(p.parent.name))
def test_normalization_preserves_object_ids(source_path) -> None:
    document = load_json(source_path)
    result = Compiler().compile(document, target="llt")
    assert result.report.ok
    normalized = result.artifacts["normalized_document"]

    before_containers, before_elements, before_doc_id = document_object_ids(document)
    after_containers, after_elements, after_doc_id = document_object_ids(normalized)

    assert before_doc_id == after_doc_id
    assert before_containers == after_containers
    assert before_elements == after_elements


def test_document_stage_does_not_mutate_input() -> None:
    from tests.contracts.helpers import REPO_ROOT

    source = REPO_ROOT / "conformance" / "spec-tests" / "document" / "minimal" / "source.json"
    document = load_json(source)
    before = json.dumps(document, sort_keys=True)
    Compiler().compile(document, target="llt")
    assert json.dumps(document, sort_keys=True) == before
