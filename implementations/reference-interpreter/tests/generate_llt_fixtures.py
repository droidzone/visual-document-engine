"""Generate behavioral conformance spec-tests for Stage 2 LLT."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from vde.compiler import Compiler
from vde.io.json_io import write_json

from tests.fixtures import (
    absolute_root,
    base_document,
    flex_container,
    flow_container,
    grid_container,
    overlay_container,
    page,
    text_element,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
SPEC_TESTS = REPO_ROOT / "conformance" / "spec-tests"


def write_case(
    category: str,
    case_name: str,
    *,
    document: dict[str, Any],
    case_id: str,
    purpose: str,
    expect_failure: bool = False,
    expected_errors: list[str] | None = None,
    write_golden: bool = True,
) -> None:
    case_dir = SPEC_TESTS / category / case_name
    case_dir.mkdir(parents=True, exist_ok=True)

    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    manifest: dict[str, Any] = {
        "id": case_id,
        "category": category,
        "rfc": ["RFC-001", "RFC-002"],
        "purpose": purpose,
        "status": "required",
    }
    if expect_failure:
        manifest["expect_failure"] = True
        manifest["expected_errors"] = expected_errors or []
    else:
        manifest["expected_ir"] = "LLT"
        stages: dict[str, str] = {"llt": "expected_llt.json"}
        manifest["stages"] = stages
        if write_golden:
            norm_result = Compiler().normalize(document)
            if norm_result.output is None:
                raise RuntimeError(f"Normalize failed for {case_id}")
            write_json(case_dir / "expected_normalized.json", norm_result.output)
            stages["normalized"] = "expected_normalized.json"

            result = Compiler().compile(document, target="llt")
            if result.output is None:
                errors = [e.code for stage in result.report.stages for e in stage.errors]
                raise RuntimeError(f"Golden generation failed for {case_id}: {errors}")
            write_json(case_dir / "expected_llt.json", result.output)

    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {category}/{case_name}")


def _minimal_document() -> dict[str, Any]:
    """Canonical minimal document (001-minimal parity)."""
    root = absolute_root()
    body = flow_container("container_body_flow", "page_1", "container_root", child_elements=["el_text_1"])
    root["child_container_ids"] = ["container_body_flow"]
    root["label"] = "Root"
    root["layout"] = {
        "position": {"x": 0, "y": 0},
        "size": {"width": 595.28, "height": 841.89},
        "coordinate_space": "page_1_space",
    }
    body["label"] = "Body flow"
    el = text_element("el_text_1", "page_1", "container_body_flow")
    el["metadata"] = {"label": "Hello"}
    el["layout"].update(
        {
            "position": {"x": 72, "y": 144},
            "size": {"width": 451.28, "height": 24},
            "margin": {"top": 0, "right": 0, "bottom": 0, "left": 0},
        }
    )
    el["binding"]["content"]["expression"] = "{{greeting}}"
    doc = base_document(
        metadata={
            "title": "Minimal Example",
            "description": None,
            "author": None,
            "created_at": "2026-07-05T10:00:00Z",
            "modified_at": "2026-07-05T10:00:00Z",
            "tags": [],
            "custom": {},
        },
        pages=[page("page_1", "container_root")],
        containers=[root, body],
        elements=[el],
    )
    return doc


def main() -> None:
    if SPEC_TESTS.exists():
        shutil.rmtree(SPEC_TESTS)
    SPEC_TESTS.mkdir(parents=True)

    # --- Document ---
    write_case(
        "document",
        "minimal",
        case_id="document.minimal",
        purpose="Smallest valid document produces deterministic LLT with flow child under absolute root.",
        document=_minimal_document(),
    )

    write_case(
        "document",
        "empty-document",
        case_id="document.empty-document",
        purpose="Page with absolute root only; empty flow emits LAYOUT_CONTAINER_EMPTY warning.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[absolute_root()],
        ),
    )

    body_only = flow_container("container_body", "page_1", "container_root", child_elements=["el_only"])
    root_sp = absolute_root()
    root_sp["child_container_ids"] = ["container_body"]
    write_case(
        "document",
        "single-page",
        case_id="document.single-page",
        purpose="Single page with one flow section and one text element.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_sp, body_only],
            elements=[text_element("el_only", "page_1", "container_body")],
        ),
    )

    root1 = absolute_root("page_1", "container_root_p1")
    body1 = flow_container("container_body_p1", "page_1", "container_root_p1", child_elements=["el_p1"])
    root1["child_container_ids"] = ["container_body_p1"]
    root2 = absolute_root("page_2", "container_root_p2")
    root2["layout"] = {"coordinate_space": "page_2_space"}
    body2 = flow_container("container_body_p2", "page_2", "container_root_p2", child_elements=["el_p2"])
    root2["child_container_ids"] = ["container_body_p2"]
    write_case(
        "document",
        "multi-page",
        case_id="document.multi-page",
        purpose="Two pages each with independent root container trees.",
        document=base_document(
            pages=[page("page_1", "container_root_p1"), page("page_2", "container_root_p2")],
            containers=[root1, body1, root2, body2],
            elements=[
                text_element("el_p1", "page_1", "container_body_p1"),
                text_element("el_p2", "page_2", "container_body_p2"),
            ],
        ),
    )

    # --- Containers ---
    empty_flow = flow_container("container_empty_flow", "page_1", "container_root")
    root_ef = absolute_root()
    root_ef["child_container_ids"] = ["container_empty_flow"]
    write_case(
        "containers",
        "empty-flow",
        case_id="containers.empty-flow",
        purpose="Flow container with no children triggers LAYOUT_CONTAINER_EMPTY warning.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ef, empty_flow],
        ),
    )

    inner = absolute_root("page_1", "container_inner")
    inner["parent_container_id"] = "container_outer_flow"
    inner["child_element_ids"] = ["el_nested"]
    outer = flow_container("container_outer_flow", "page_1", "container_root", child_containers=["container_inner"])
    root_nf = absolute_root()
    root_nf["child_container_ids"] = ["container_outer_flow"]
    write_case(
        "containers",
        "nested-flow",
        case_id="containers.nested-flow",
        purpose="Flow container nesting absolute child with in-flow element.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_nf, outer, inner],
            elements=[text_element("el_nested", "page_1", "container_inner", in_flow=False)],
        ),
    )

    header = overlay_container("container_overlay_header", "page_1", "container_root", layer="header", child_elements=["el_header"])
    body_ov = flow_container("container_body", "page_1", "container_root", child_elements=["el_body"])
    root_ov = absolute_root()
    root_ov["child_container_ids"] = ["container_overlay_header", "container_body"]
    write_case(
        "containers",
        "overlay",
        case_id="containers.overlay",
        purpose="Overlay header and flow body under absolute root.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ov, header, body_ov],
            elements=[
                text_element("el_header", "page_1", "container_overlay_header", in_flow=False, overlay=True),
                text_element("el_body", "page_1", "container_body"),
            ],
        ),
    )

    hdr = overlay_container("container_hdr", "page_1", "container_root", layer="header", child_elements=["el_hdr"])
    ftr = overlay_container("container_ftr", "page_1", "container_root", layer="footer", child_elements=["el_ftr"])
    body_mo = flow_container("container_body", "page_1", "container_root", child_elements=["el_body"])
    root_mo = absolute_root()
    root_mo["child_container_ids"] = ["container_hdr", "container_body", "container_ftr"]
    write_case(
        "containers",
        "multiple-overlays",
        case_id="containers.multiple-overlays",
        purpose="Multiple overlay layers (header and footer) with flow body.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_mo, hdr, ftr, body_mo],
            elements=[
                text_element("el_hdr", "page_1", "container_hdr", in_flow=False, overlay=True),
                text_element("el_ftr", "page_1", "container_ftr", in_flow=False, overlay=True),
                text_element("el_body", "page_1", "container_body"),
            ],
        ),
    )

    write_case(
        "containers",
        "mixed-flow-overlay",
        case_id="containers.mixed-flow-overlay",
        purpose="Same as overlay case — validates mixed flow and overlay siblings.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ov, header, body_ov],
            elements=[
                text_element("el_header", "page_1", "container_overlay_header", in_flow=False, overlay=True),
                text_element("el_body", "page_1", "container_body"),
            ],
        ),
    )

    level3 = absolute_root("page_1", "container_l3")
    level3["parent_container_id"] = "container_l2"
    level3["child_element_ids"] = ["el_deep"]
    level2 = flow_container("container_l2", "page_1", "container_l1", child_containers=["container_l3"])
    level1 = absolute_root("page_1", "container_l1")
    level1["parent_container_id"] = "container_root"
    level1["child_container_ids"] = ["container_l2"]
    root_deep = absolute_root()
    root_deep["child_container_ids"] = ["container_l1"]
    write_case(
        "containers",
        "deep-nesting",
        case_id="containers.deep-nesting",
        purpose="Three-level container hierarchy (absolute → flow → absolute).",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_deep, level1, level2, level3],
            elements=[text_element("el_deep", "page_1", "container_l3", in_flow=False)],
        ),
    )

    flex = flex_container("container_flex", "page_1", "container_root", child_elements=["el_a", "el_b"])
    root_flex = absolute_root()
    root_flex["child_container_ids"] = ["container_flex"]
    write_case(
        "containers",
        "flex-row",
        case_id="containers.flex-row",
        purpose="Flex row container with two flex_item elements.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_flex, flex],
            elements=[
                text_element("el_a", "page_1", "container_flex"),
                text_element("el_b", "page_1", "container_flex"),
            ],
        ),
    )

    grid = grid_container(
        "container_grid",
        "page_1",
        "container_root",
        child_elements=["el_g1", "el_g2"],
        cell_assignments=[
            {"element_id": "el_g1", "row": 0, "column": 0},
            {"element_id": "el_g2", "row": 0, "column": 1},
        ],
    )
    root_grid = absolute_root()
    root_grid["child_container_ids"] = ["container_grid"]
    write_case(
        "containers",
        "grid-basic",
        case_id="containers.grid-basic",
        purpose="Grid container with cell assignments for all children.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_grid, grid],
            elements=[
                text_element("el_g1", "page_1", "container_grid"),
                text_element("el_g2", "page_1", "container_grid"),
            ],
        ),
    )

    # --- Ordering ---
    body_ord = flow_container(
        "container_body",
        "page_1",
        "container_root",
        child_elements=["el_c", "el_a", "el_b"],
        flow_sequence=["el_a", "el_b", "el_c"],
    )
    root_ord = absolute_root()
    root_ord["child_container_ids"] = ["container_body"]
    write_case(
        "ordering",
        "flow-sequence",
        case_id="ordering.flow-sequence",
        purpose="flow_sequence reorders child elements in LLT output.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ord, body_ord],
            elements=[
                text_element("el_a", "page_1", "container_body"),
                text_element("el_b", "page_1", "container_body"),
                text_element("el_c", "page_1", "container_body"),
            ],
        ),
    )

    body_exp = flow_container(
        "container_body",
        "page_1",
        "container_root",
        child_elements=["el_z", "el_y"],
        flow_sequence=["el_y", "el_z"],
    )
    root_exp = absolute_root()
    root_exp["child_container_ids"] = ["container_body"]
    write_case(
        "ordering",
        "explicit-ordering",
        case_id="ordering.explicit-ordering",
        purpose="Explicit flow_sequence differs from child_element_ids declaration order.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_exp, body_exp],
            elements=[
                text_element("el_y", "page_1", "container_body"),
                text_element("el_z", "page_1", "container_body"),
            ],
        ),
    )

    write_case(
        "ordering",
        "sibling-stability",
        case_id="ordering.sibling-stability",
        purpose="Identical structure on two pages yields parallel LLT sibling order.",
        document=base_document(
            pages=[page("page_1", "container_root_p1"), page("page_2", "container_root_p2")],
            containers=[root1, body1, root2, body2],
            elements=[
                text_element("el_p1", "page_1", "container_body_p1"),
                text_element("el_p2", "page_2", "container_body_p2"),
            ],
        ),
    )

    body_co = flow_container(
        "container_body",
        "page_1",
        "container_root",
        child_containers=["container_side"],
        child_elements=["el_first"],
    )
    side = absolute_root("page_1", "container_side")
    side["parent_container_id"] = "container_body"
    side["child_element_ids"] = ["el_side"]
    root_co = absolute_root()
    root_co["child_container_ids"] = ["container_body"]
    write_case(
        "ordering",
        "child-order-stable",
        case_id="ordering.child-order-stable",
        purpose="Elements precede nested containers in natural child ordering.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_co, body_co, side],
            elements=[
                text_element("el_first", "page_1", "container_body"),
                text_element("el_side", "page_1", "container_side", in_flow=False),
            ],
        ),
    )

    # --- Groups / migration ---
    body_grp = flow_container("container_body", "page_1", "container_root", child_elements=["el_grouped"])
    root_grp = absolute_root()
    root_grp["child_container_ids"] = ["container_body"]
    write_case(
        "migration",
        "myopip-grouped-elements",
        case_id="migration.myopip-grouped-elements",
        purpose="Grouped element receives group_ref in LLT (MyOPIP row pattern).",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_grp, body_grp],
            elements=[text_element("el_grouped", "page_1", "container_body")],
            groups=[{"id": "group_row", "label": "Row", "element_ids": ["el_grouped"], "metadata": {}, "extensions": {}}],
        ),
    )

    sticky_hdr = overlay_container("container_sticky", "page_1", "container_root", layer="header", child_elements=["el_sticky"])
    sticky_body = flow_container("container_content", "page_1", "container_root", child_elements=["el_content"])
    root_sticky = absolute_root()
    root_sticky["child_container_ids"] = ["container_sticky", "container_content"]
    write_case(
        "migration",
        "myopip-sticky-headers",
        case_id="migration.myopip-sticky-headers",
        purpose="Sticky header overlay with scrolling flow body (MyOPIP report pattern).",
        document=base_document(
            metadata={"title": "MyOPIP Report", "description": None, "author": None, "created_at": "2026-07-05T10:00:00Z", "modified_at": "2026-07-05T10:00:00Z", "tags": ["myopip"], "custom": {}},
            pages=[page("page_1", "container_root")],
            containers=[root_sticky, sticky_hdr, sticky_body],
            elements=[
                text_element("el_sticky", "page_1", "container_sticky", in_flow=False, overlay=True),
                text_element("el_content", "page_1", "container_content"),
            ],
        ),
    )

    sec1 = flow_container("container_sec1", "page_1", "container_root", child_elements=["el_s1"])
    sec2 = flow_container("container_sec2", "page_1", "container_root", child_elements=["el_s2", "el_s3"])
    root_complex = absolute_root()
    root_complex["child_container_ids"] = ["container_sec1", "container_sec2"]
    write_case(
        "migration",
        "myopip-complex",
        case_id="migration.myopip-complex",
        purpose="Multi-section flow layout mimicking complex MyOPIP documents.",
        document=base_document(
            metadata={"title": "Complex MyOPIP", "description": None, "author": None, "created_at": "2026-07-05T10:00:00Z", "modified_at": "2026-07-05T10:00:00Z", "tags": ["myopip"], "custom": {}},
            pages=[page("page_1", "container_root")],
            containers=[root_complex, sec1, sec2],
            elements=[
                text_element("el_s1", "page_1", "container_sec1"),
                text_element("el_s2", "page_1", "container_sec2"),
                text_element("el_s3", "page_1", "container_sec2"),
            ],
        ),
    )

    write_case(
        "migration",
        "myopip-minimal",
        case_id="migration.myopip-minimal",
        purpose="Minimal MyOPIP-style document with title metadata and single body flow.",
        document=base_document(
            metadata={"title": "MyOPIP Minimal", "description": None, "author": None, "created_at": "2026-07-05T10:00:00Z", "modified_at": "2026-07-05T10:00:00Z", "tags": ["myopip"], "custom": {}},
            pages=[page("page_1", "container_root")],
            containers=[root_sp, body_only],
            elements=[text_element("el_only", "page_1", "container_body")],
        ),
    )

    # --- Validation (fail cases) ---
    body_dup = flow_container("container_body", "page_1", "container_root", child_elements=["el_dup"])
    side_dup = flow_container("container_side", "page_1", "container_root", child_elements=["el_dup"])
    root_dup = absolute_root()
    root_dup["child_container_ids"] = ["container_body", "container_side"]
    write_case(
        "validation",
        "duplicate-element",
        case_id="validation.duplicate-element",
        purpose="Same element referenced in two containers must fail with LAYOUT_ELEMENT_DUPLICATE.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_dup, body_dup, side_dup],
            elements=[text_element("el_dup", "page_1", "container_body")],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_ELEMENT_DUPLICATE"],
        write_golden=False,
    )

    body_orph = flow_container("container_body", "page_1", "container_root", child_elements=[])
    root_orph = absolute_root()
    root_orph["child_container_ids"] = ["container_body"]
    write_case(
        "validation",
        "orphan-element",
        case_id="validation.orphan-element",
        purpose="Element declared but not linked in container children must fail.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_orph, body_orph],
            elements=[text_element("el_orphan", "page_1", "container_body")],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_ELEMENT_ORPHAN"],
        write_golden=False,
    )

    overlay_bad = overlay_container("container_overlay", "page_1", "container_flow", layer="header", child_elements=[])
    flow_bad = flow_container("container_flow", "page_1", "container_root", child_containers=["container_overlay"])
    root_ip = absolute_root()
    root_ip["child_container_ids"] = ["container_flow"]
    write_case(
        "validation",
        "invalid-parent",
        case_id="validation.invalid-parent",
        purpose="Overlay container nested under flow container is forbidden.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ip, flow_bad, overlay_bad],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_INVALID_NESTING"],
        write_golden=False,
    )

    flow_in_ov = flow_container("container_flow_inner", "page_1", "container_overlay", child_elements=[])
    overlay_parent = overlay_container("container_overlay", "page_1", "container_root", layer="header", child_elements=[])
    overlay_parent["child_container_ids"] = ["container_flow_inner"]
    root_ino = absolute_root()
    root_ino["child_container_ids"] = ["container_overlay"]
    write_case(
        "validation",
        "invalid-nesting",
        case_id="validation.invalid-nesting",
        purpose="Flow container nested under overlay container emits LAYOUT_FLOW_IN_OVERLAY.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_ino, overlay_parent, flow_in_ov],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_FLOW_IN_OVERLAY"],
        write_golden=False,
    )

    c_a = absolute_root("page_1", "container_a")
    c_b = absolute_root("page_1", "container_b")
    c_a["parent_container_id"] = None
    c_b["parent_container_id"] = "container_a"
    c_a["child_container_ids"] = ["container_b"]
    c_b["child_container_ids"] = ["container_a"]
    write_case(
        "validation",
        "flow-cycle",
        case_id="validation.flow-cycle",
        purpose="Child-reference cycle detected at LLT build (LAYOUT_FLOW_CYCLE).",
        document=base_document(
            pages=[page("page_1", "container_a")],
            containers=[c_a, c_b],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_FLOW_CYCLE"],
        write_golden=False,
    )

    conflict_el = text_element("el_conflict", "page_1", "container_body", in_flow=True, overlay=True)
    body_conf = flow_container("container_body", "page_1", "container_root", child_elements=["el_conflict"])
    root_conf = absolute_root()
    root_conf["child_container_ids"] = ["container_body"]
    write_case(
        "validation",
        "overlay-flow-conflict",
        case_id="validation.overlay-flow-conflict",
        purpose="Element with overlay.enabled and flow != none is rejected.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_conf, body_conf],
            elements=[conflict_el],
        ),
        expect_failure=True,
        expected_errors=["VAL-008", "LAYOUT_OVERLAY_FLOW_CONFLICT"],
        write_golden=False,
    )

    grid_bad = grid_container(
        "container_grid",
        "page_1",
        "container_root",
        child_elements=["el_assigned", "el_missing"],
        cell_assignments=[{"element_id": "el_assigned", "row": 0, "column": 0}],
    )
    root_gbad = absolute_root()
    root_gbad["child_container_ids"] = ["container_grid"]
    write_case(
        "validation",
        "grid-unplaced-child",
        case_id="validation.grid-unplaced-child",
        purpose="Grid child without cell assignment emits LAYOUT_GRID_UNPLACED_CHILD.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_gbad, grid_bad],
            elements=[
                text_element("el_assigned", "page_1", "container_grid"),
                text_element("el_missing", "page_1", "container_grid"),
            ],
        ),
        expect_failure=True,
        expected_errors=["LAYOUT_GRID_UNPLACED_CHILD"],
        write_golden=False,
    )

    body_fsm = flow_container(
        "container_body",
        "page_1",
        "container_root",
        child_elements=["el_ok"],
        flow_sequence=["el_missing"],
    )
    root_fsm = absolute_root()
    root_fsm["child_container_ids"] = ["container_body"]
    write_case(
        "validation",
        "flow-sequence-mismatch",
        case_id="validation.flow-sequence-mismatch",
        purpose="flow_sequence referencing unknown element fails validation.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_fsm, body_fsm],
            elements=[text_element("el_ok", "page_1", "container_body")],
        ),
        expect_failure=True,
        expected_errors=["VAL-007"],
        write_golden=False,
    )

    overlay_mis = overlay_container("container_overlay", "page_1", "container_root", layer="header", child_elements=["el_no_overlay"])
    root_om = absolute_root()
    root_om["child_container_ids"] = ["container_overlay"]
    write_case(
        "validation",
        "overlay-misuse",
        case_id="validation.overlay-misuse",
        purpose="Non-overlay element under overlay container is rejected.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root_om, overlay_mis],
            elements=[text_element("el_no_overlay", "page_1", "container_overlay", overlay=False, in_flow=False)],
        ),
        expect_failure=True,
        expected_errors=["LLT-005"],
        write_golden=False,
    )

    # Regression placeholder
    regression_dir = SPEC_TESTS / "regression"
    regression_dir.mkdir(parents=True, exist_ok=True)
    (regression_dir / "README.md").write_text(
        "# Regression cases\n\nEvery future bug gets a permanent test here before the fix lands.\n",
        encoding="utf-8",
    )

    case_count = len(list(SPEC_TESTS.rglob("manifest.json")))
    print(f"\nGenerated {case_count} conformance cases under {SPEC_TESTS}")


if __name__ == "__main__":
    main()
