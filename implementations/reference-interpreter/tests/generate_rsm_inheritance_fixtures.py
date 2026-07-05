"""Generate Stage 3.3 RSM inheritance conformance cases."""

from __future__ import annotations

import json
from pathlib import Path

from vde.compiler import Compiler
from vde.io.json_io import write_json

from tests.fixtures import (
    absolute_root,
    base_document,
    flow_container,
    page,
    text_element,
    with_container_style,
)

ROOT = Path(__file__).resolve().parents[3] / "conformance" / "spec-tests"


def write_case(
    category: str,
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
    status: str = "required",
) -> None:
    case_dir = ROOT / category / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    if status == "deferred":
        manifest = {
            "id": case_id,
            "category": category,
            "rfc": ["RFC-001", "RFC-002", "RFC-003"],
            "purpose": purpose,
            "expected_ir": "RSM",
            "stages": {"llt": "expected_llt.json", "rsm": "expected_rsm.json"},
            "status": "deferred",
        }
        (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote deferred {category}/{case_name}")
        return

    result = Compiler().compile(document, target="rsm")
    if result.output is None:
        errors = [e.code for stage in result.report.stages for e in stage.errors]
        raise RuntimeError(f"RSM generation failed for {case_id}: {errors}")

    write_json(case_dir / "expected_rsm.json", result.output)
    manifest = {
        "id": case_id,
        "category": category,
        "rfc": ["RFC-001", "RFC-002", "RFC-003"],
        "purpose": purpose,
        "expected_ir": "RSM",
        "stages": {"llt": "expected_llt.json", "rsm": "expected_rsm.json"},
        "status": status,
    }
    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    llt = Compiler().compile(document, target="llt").output
    if llt is not None:
        write_json(case_dir / "expected_llt.json", llt)

    print(f"Wrote {category}/{case_name}")


def _base_chain(*, child_elements: list[str], styled_containers: list[tuple[str, dict]] | None = None) -> tuple[list, list]:
    root = absolute_root()
    body = flow_container("container_body", "page_1", "container_root", child_elements=child_elements)
    root["child_container_ids"] = ["container_body"]
    containers: list = [root, body]
    if styled_containers:
        for container_id, style in styled_containers:
            if container_id == "container_root":
                containers[0] = with_container_style(containers[0], style)
            elif container_id == "container_body":
                containers[1] = with_container_style(containers[1], style)
    return containers, [page("page_1", "container_root")]


def main() -> None:
    parent_style = {
        "font": {"size": {"value": "12pt"}, "weight": {"value": "bold"}},
        "color": {"foreground": {"value": "#000000"}},
    }
    containers, pages = _base_chain(
        child_elements=["el_child"],
        styled_containers=[("container_body", parent_style)],
    )
    write_case(
        "rsm/inheritance",
        "parent-only",
        case_id="rsm.inheritance.parent-only",
        purpose="Element with empty inline style inherits all properties from ancestor container.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[text_element("el_child", "page_1", "container_body", style={})],
        ),
    )

    containers, pages = _base_chain(
        child_elements=["el_child"],
        styled_containers=[("container_body", parent_style)],
    )
    write_case(
        "rsm/inheritance",
        "child-override",
        case_id="rsm.inheritance.child-override",
        purpose="Explicit element property overrides inherited container property.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_child",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#ff0000"}}},
                )
            ],
        ),
    )

    outer = with_container_style(
        flow_container("container_outer", "page_1", "container_root", child_containers=["container_inner"]),
        {"font": {"size": {"value": "14pt"}}},
    )
    inner = with_container_style(
        flow_container("container_inner", "page_1", "container_outer", child_elements=["el_child"]),
        {"font": {"weight": {"value": "bold"}}},
    )
    root = absolute_root()
    root["child_container_ids"] = ["container_outer"]
    write_case(
        "rsm/inheritance",
        "nested-override",
        case_id="rsm.inheritance.nested-override",
        purpose="Multi-level container chain merges properties; element override wins locally.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, outer, inner],
            elements=[
                text_element(
                    "el_child",
                    "page_1",
                    "container_inner",
                    style={"color": {"foreground": {"value": "#00ff00"}}},
                )
            ],
        ),
    )

    containers, pages = _base_chain(
        child_elements=["el_child"],
        styled_containers=[
            (
                "container_body",
                {
                    "font": {"size": {"value": "12pt"}},
                    "color": {"foreground": {"value": "#111111"}},
                },
            )
        ],
    )
    write_case(
        "rsm/inheritance",
        "missing-property",
        case_id="rsm.inheritance.missing-property",
        purpose="Unset properties inherit; declared properties on child do not block unrelated inherited keys.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_child",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#222222"}}},
                )
            ],
        ),
    )

    containers, pages = _base_chain(
        child_elements=["el_child"],
        styled_containers=[("container_body", {"color": {"foreground": {"value": "#000000"}}})],
    )
    write_case(
        "rsm/inheritance",
        "null-override",
        case_id="rsm.inheritance.null-override",
        purpose="Explicit null on a property path blocks inheritance for that property.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_child",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": None}},
                )
            ],
        ),
    )

    level1 = with_container_style(
        flow_container("c1", "page_1", "container_root", child_containers=["c2"]),
        {"font": {"size": {"value": "10pt"}}},
    )
    level2 = with_container_style(
        flow_container("c2", "page_1", "c1", child_containers=["c3"]),
        {"font": {"weight": {"value": "normal"}}},
    )
    level3 = with_container_style(
        flow_container("c3", "page_1", "c2", child_containers=["c4"]),
        {"color": {"foreground": {"value": "#333333"}}},
    )
    level4 = flow_container("c4", "page_1", "c3", child_elements=["el_deep"])
    root = absolute_root()
    root["child_container_ids"] = ["c1"]
    write_case(
        "rsm/inheritance",
        "deep-inheritance",
        case_id="rsm.inheritance.deep-inheritance",
        purpose="Properties accumulate across four container levels before reaching element.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, level1, level2, level3, level4],
            elements=[text_element("el_deep", "page_1", "c4", style={})],
        ),
    )

    containers, pages = _base_chain(
        child_elements=["el_a", "el_b"],
        styled_containers=[("container_body", {"font": {"size": {"value": "11pt"}}})],
    )
    write_case(
        "rsm/inheritance",
        "sibling-isolation",
        case_id="rsm.inheritance.sibling-isolation",
        purpose="Sibling elements inherit the same ancestor context independently.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element("el_a", "page_1", "container_body", style={}),
                text_element(
                    "el_b",
                    "page_1",
                    "container_body",
                    style={"font": {"weight": {"value": "bold"}}},
                ),
            ],
        ),
    )

    outer = with_container_style(
        flow_container("container_outer", "page_1", "container_root", child_containers=["container_inner"]),
        {"font": {"family": {"value": "Helvetica"}}},
    )
    inner = with_container_style(
        flow_container("container_inner", "page_1", "container_outer", child_elements=["el_nested"]),
        {"font": {"size": {"value": "13pt"}}},
    )
    root = absolute_root()
    root["child_container_ids"] = ["container_outer"]
    write_case(
        "rsm/inheritance",
        "nested-containers",
        case_id="rsm.inheritance.nested-containers",
        purpose="Nested containers each contribute distinct inherited properties.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, outer, inner],
            elements=[text_element("el_nested", "page_1", "container_inner", style={})],
        ),
    )

    write_case(
        "rsm/inheritance",
        "inherit-keyword",
        case_id="rsm.inheritance.inherit-keyword",
        purpose="Placeholder for explicit inherit keyword semantics when reserved by specification.",
        document=base_document(),
        status="deferred",
    )


if __name__ == "__main__":
    main()
