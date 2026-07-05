"""Unit tests for Stage 3.3 property-level inheritance."""

from __future__ import annotations

from vde.stages.rsm.compose import CompositionContext, build_merge_layers
from vde.stages.rsm.inheritance import (
    ancestor_chain,
    build_llt_parent_map,
    merge_inherited_properties,
)
from vde.stages.rsm.style_copy import index_document_styles


def test_merge_child_overrides_parent_property() -> None:
    layers = [
        ("container:parent", {"font": {"size": {"value": "12pt"}, "weight": {"value": "bold"}}}),
        ("element:child", {"color": {"foreground": {"value": "#ff0000"}}}),
    ]
    resolved, _ = merge_inherited_properties(layers)
    assert resolved["font"]["size"]["value"] == "12pt"
    assert resolved["font"]["weight"]["value"] == "bold"
    assert resolved["color"]["foreground"]["value"] == "#ff0000"


def test_merge_property_level_not_whole_object() -> None:
    layers = [
        ("container:parent", {"font": {"size": {"value": "12pt"}}, "color": {"foreground": {"value": "#000"}}}),
        ("element:child", {"color": {"foreground": {"value": "#f00"}}}),
    ]
    resolved, _ = merge_inherited_properties(layers)
    assert resolved["font"]["size"]["value"] == "12pt"
    assert resolved["color"]["foreground"]["value"] == "#f00"


def test_null_override_blocks_inheritance() -> None:
    layers = [
        ("container:parent", {"color": {"foreground": {"value": "#000"}}}),
        ("element:child", {"color": {"foreground": None}}),
    ]
    resolved, _ = merge_inherited_properties(layers)
    assert "color" not in resolved


def test_sibling_layers_are_independent() -> None:
    parent = {"font": {"size": {"value": "11pt"}}}
    child_a = merge_inherited_properties([("container:body", parent)])[0]
    child_b = merge_inherited_properties(
        [
            ("container:body", parent),
            ("element:el_b", {"font": {"weight": {"value": "bold"}}}),
        ]
    )[0]
    assert child_a == {"font": {"size": {"value": "11pt"}}}
    assert child_b["font"]["size"]["value"] == "11pt"
    assert child_b["font"]["weight"]["value"] == "bold"


def test_ancestor_chain_is_deterministic() -> None:
    llt = {
        "pages": [
            {
                "page_id": "page_1",
                "root": {
                    "source_id": "root",
                    "node_type": "container",
                    "children": [
                        {
                            "source_id": "mid",
                            "node_type": "container",
                            "children": [{"source_id": "el", "node_type": "element", "children": []}],
                        }
                    ],
                },
            }
        ]
    }
    parent_map = build_llt_parent_map(llt)
    assert ancestor_chain("el", parent_map) == ["root", "mid"]


def test_resolve_uses_only_llt_parent_chain() -> None:
    document = {
        "elements": [{"id": "el", "style": {}}],
        "containers": [
            {
                "id": "mid",
                "extensions": {"style": {"font": {"size": {"value": "10pt"}}}},
            }
        ],
    }
    llt = {
        "pages": [
            {
                "page_id": "page_1",
                "root": {
                    "source_id": "root",
                    "node_type": "container",
                    "children": [
                        {
                            "source_id": "mid",
                            "node_type": "container",
                            "children": [{"source_id": "el", "node_type": "element", "children": []}],
                        }
                    ],
                },
            }
        ]
    }
    ctx = CompositionContext.from_document(document, llt)
    from vde.stages.rsm.compose import compose_node_style

    result = compose_node_style("el", "element", ctx, debug_origins=True)
    assert result.resolved_style["font"]["size"]["value"] == "10pt"
    assert result.style_origin is not None
    assert result.style_origin["font"]["size"] == "inherited"


def test_build_merge_layers_excludes_non_ancestors() -> None:
    document = {
        "elements": [{"id": "el", "style": {}}],
        "containers": [
            {"id": "other", "extensions": {"style": {"font": {"size": {"value": "99pt"}}}}},
            {"id": "mid", "extensions": {"style": {"font": {"size": {"value": "10pt"}}}}},
        ],
    }
    llt = {
        "pages": [
            {
                "page_id": "page_1",
                "root": {
                    "source_id": "root",
                    "node_type": "container",
                    "children": [
                        {
                            "source_id": "mid",
                            "node_type": "container",
                            "children": [{"source_id": "el", "node_type": "element", "children": []}],
                        }
                    ],
                },
            }
        ]
    }
    ctx = CompositionContext.from_document(document, llt)
    layers = build_merge_layers("el", "element", ctx)
    inherited = [layer for layer in layers if layer[0].startswith("inherited:")]
    assert len(inherited) == 1
    assert inherited[0][0] == "inherited:mid"
