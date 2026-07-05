"""Verify canonical JSON matches language-neutral test vectors."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from vde.io.json_io import canonical_dumps, load_json

VECTORS = Path(__file__).resolve().parents[3] / "conformance" / "fixtures" / "serialization" / "canonical-vectors.json"


@pytest.mark.parametrize("vector", load_json(VECTORS), ids=lambda v: v["id"])
def test_canonical_vector(vector: dict) -> None:
    assert canonical_dumps(vector["input"]) == vector["expected"]
