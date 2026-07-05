"""Generate Stage 3 RSM conformance cases."""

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
)

ROOT = Path(__file__).resolve().parents[3] / "conformance" / "spec-tests"


def write_case(
    category: str,
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
    token_catalog: dict | None = None,
) -> None:
    case_dir = ROOT / category / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    if token_catalog is not None:
        write_json(case_dir / "token_catalog.json", token_catalog)

    catalog_data = token_catalog
    if catalog_data is None and (case_dir / "token_catalog.json").exists():
        catalog_data = json.loads((case_dir / "token_catalog.json").read_text(encoding="utf-8"))

    result = Compiler().compile(document, target="rsm", token_catalog=catalog_data)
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
        "status": "required",
    }
    if catalog_data is not None:
        manifest["token_catalog"] = "token_catalog.json"
    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    llt = Compiler().compile(document, target="llt").output
    if llt is not None:
        write_json(case_dir / "expected_llt.json", llt)

    print(f"Wrote {category}/{case_name}")


def main() -> None:
    body = flow_container("container_body", "page_1", "container_root", child_elements=["el_styled"])
    root = absolute_root()
    root["child_container_ids"] = ["container_body"]
    inline_style = {
        "font": {
            "family": {"value": "Helvetica"},
            "size": {"value": "12pt"},
            "weight": {"value": "bold"},
        },
        "color": {"foreground": {"value": "#222222"}},
    }
    write_case(
        "rsm",
        "copy-inline-style",
        case_id="rsm.copy-inline-style",
        purpose="Element inline style copied verbatim into RSM resolved_style.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[text_element("el_styled", "page_1", "container_body", style=inline_style)],
        ),
    )

    body2 = flow_container("container_body", "page_1", "container_root", child_elements=["el_a", "el_b"])
    root2 = absolute_root()
    root2["child_container_ids"] = ["container_body"]
    write_case(
        "rsm",
        "copy-multi-element",
        case_id="rsm.copy-multi-element",
        purpose="Multiple elements each receive independent verbatim style copies — no merging.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root2, body2],
            elements=[
                text_element(
                    "el_a",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#111111"}}},
                ),
                text_element(
                    "el_b",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#222222"}}},
                ),
            ],
        ),
    )

    token_style = {
        "font": {
            "family": {"token": "font.body"},
            "size": {"value": "11pt"},
        },
        "color": {"foreground": {"token": "text.primary"}},
    }
    body3 = flow_container("container_body", "page_1", "container_root", child_elements=["el_token"])
    root3 = absolute_root()
    root3["child_container_ids"] = ["container_body"]
    write_case(
        "rsm",
        "copy-token-reference",
        case_id="rsm.copy-token-reference",
        purpose="Token references resolve to concrete values when catalog supplied (Stage 3.4).",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root3, body3],
            elements=[text_element("el_token", "page_1", "container_body", style=token_style)],
        ),
        token_catalog=json.loads(
            (
                Path(__file__).resolve().parents[3]
                / "conformance"
                / "fixtures"
                / "token-catalogs"
                / "default.json"
            ).read_text(encoding="utf-8")
        ),
    )


if __name__ == "__main__":
    main()
