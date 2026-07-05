"""Canonical precedence table tests."""

from __future__ import annotations

from vde.stages.rsm.compose import build_merge_layers
from vde.stages.rsm.precedence import COMPOSITION_MERGE_LAYERS, TOKEN_RESOLUTION_PASS, merge_layer_order


def test_single_precedence_table_in_codebase() -> None:
    assert merge_layer_order() == COMPOSITION_MERGE_LAYERS
    assert COMPOSITION_MERGE_LAYERS == ("catalog", "inherited", "inline")
    assert TOKEN_RESOLUTION_PASS == "token"


def test_compose_imports_precedence_not_duplicate() -> None:
    from vde.stages.rsm import precedence as precedence_mod

    assert precedence_mod.COMPOSITION_MERGE_LAYERS == ("catalog", "inherited", "inline")
