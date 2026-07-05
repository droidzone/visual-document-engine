"""Generate Stage 3.5 RSM composition conformance cases."""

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
    text_element_with_style_ref,
    with_container_style,
    with_style_catalog,
)

ROOT = Path(__file__).resolve().parents[3] / "conformance" / "spec-tests"
DEFAULT_TOKEN_CATALOG = (
    Path(__file__).resolve().parents[3] / "conformance" / "fixtures" / "token-catalogs" / "default.json"
)

CATALOG_BODY = {
    "catalog_id": "style_body",
    "label": "Body",
    "style": {
        "font": {"size": {"value": "11pt"}, "weight": {"value": "normal"}},
        "color": {"foreground": {"value": "#111111"}},
    },
}
CATALOG_HEADING = {
    "catalog_id": "style_heading",
    "label": "Heading",
    "style": {
        "font": {"size": {"value": "18pt"}, "weight": {"value": "bold"}},
        "color": {"foreground": {"value": "#000000"}},
    },
}


def write_case(
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
    token_catalog: dict | None = None,
) -> None:
    case_dir = ROOT / "rsm" / "composition" / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    catalog_data = token_catalog
    if catalog_data is None and (case_dir / "token_catalog.json").exists():
        catalog_data = json.loads((case_dir / "token_catalog.json").read_text(encoding="utf-8"))
    if catalog_data is not None:
        write_json(case_dir / "token_catalog.json", catalog_data)

    result = Compiler().compile(document, target="rsm", token_catalog=catalog_data)
    if result.output is None:
        errors = [e.code for stage in result.report.stages for e in stage.errors]
        raise RuntimeError(f"RSM generation failed for {case_id}: {errors}")

    write_json(case_dir / "expected_rsm.json", result.output)
    manifest = {
        "id": case_id,
        "category": "rsm/composition",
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
    print(f"Wrote rsm/composition/{case_name}")


def _chain(child_elements: list[str]) -> tuple[list, list]:
    root = absolute_root()
    body = flow_container("container_body", "page_1", "container_root", child_elements=child_elements)
    root["child_container_ids"] = ["container_body"]
    return [root, body], [page("page_1", "container_root")]


def main() -> None:
    containers, pages = _chain(["el"])
    write_case(
        "catalog-only",
        case_id="rsm.composition.catalog-only",
        purpose="Single layer: style catalog via style_ref only.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[text_element_with_style_ref("el", "page_1", "container_body", style_ref="style_body")],
            ),
            [CATALOG_BODY],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "12pt"}}})
    write_case(
        "inheritance-only",
        case_id="rsm.composition.inheritance-only",
        purpose="Single layer: inherited container style only.",
        document=base_document(
            pages=pages,
            containers=[containers[0], styled],
            elements=[text_element("el", "page_1", "container_body", style={})],
        ),
    )

    containers, pages = _chain(["el"])
    write_case(
        "inline-only",
        case_id="rsm.composition.inline-only",
        purpose="Single layer: element inline style only.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[text_element("el", "page_1", "container_body", style={"color": {"foreground": {"value": "#ff0000"}}})],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "10pt"}}})
    write_case(
        "catalog-inheritance",
        case_id="rsm.composition.catalog-inheritance",
        purpose="Two layers: catalog base with inherited override winning on same property.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=[containers[0], styled],
                elements=[text_element_with_style_ref("el", "page_1", "container_body", style_ref="style_body")],
            ),
            [CATALOG_BODY],
        ),
    )

    containers, pages = _chain(["el"])
    write_case(
        "catalog-inline",
        case_id="rsm.composition.catalog-inline",
        purpose="Two layers: catalog + inline override.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[
                    text_element_with_style_ref(
                        "el",
                        "page_1",
                        "container_body",
                        style_ref="style_body",
                        style_overrides={"color": {"foreground": {"value": "#00ff00"}}},
                    )
                ],
            ),
            [CATALOG_BODY],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "12pt"}}})
    write_case(
        "inheritance-inline",
        case_id="rsm.composition.inheritance-inline",
        purpose="Two layers: inheritance + inline override.",
        document=base_document(
            pages=pages,
            containers=[containers[0], styled],
            elements=[
                text_element(
                    "el",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#222222"}}},
                )
            ],
        ),
    )

    token_cat = json.loads(DEFAULT_TOKEN_CATALOG.read_text(encoding="utf-8"))
    containers, pages = _chain(["el"])
    write_case(
        "inline-token",
        case_id="rsm.composition.inline-token",
        purpose="Two layers: inline style with token resolution pass.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "font.body"}}},
                )
            ],
        ),
        token_catalog=token_cat,
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "10pt"}}})
    write_case(
        "catalog-inheritance-inline",
        case_id="rsm.composition.catalog-inheritance-inline",
        purpose="Three layers: catalog + inheritance + inline.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=[containers[0], styled],
                elements=[
                    text_element_with_style_ref(
                        "el",
                        "page_1",
                        "container_body",
                        style_ref="style_heading",
                        style_overrides={"color": {"foreground": {"value": "#ff0000"}}},
                    )
                ],
            ),
            [CATALOG_HEADING, CATALOG_BODY],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"color": {"foreground": {"token": "text.primary"}}})
    write_case(
        "inheritance-inline-token",
        case_id="rsm.composition.inheritance-inline-token",
        purpose="Three layers: inheritance + inline + token resolution.",
        document=base_document(
            pages=pages,
            containers=[containers[0], styled],
            elements=[
                text_element(
                    "el",
                    "page_1",
                    "container_body",
                    style={"font": {"weight": {"value": "bold"}}},
                )
            ],
        ),
        token_catalog=token_cat,
    )

    containers, pages = _chain(["el"])
    write_case(
        "catalog-inline-token",
        case_id="rsm.composition.catalog-inline-token",
        purpose="Three layers: catalog + inline + token.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[
                    text_element_with_style_ref(
                        "el",
                        "page_1",
                        "container_body",
                        style_ref="style_heading",
                        style_overrides={"font": {"family": {"token": "font.body"}}},
                    )
                ],
            ),
            [CATALOG_HEADING],
        ),
        token_catalog=token_cat,
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "10pt"}}})
    write_case(
        "full-stack",
        case_id="rsm.composition.full-stack",
        purpose="Four layers: catalog + inheritance + inline + token resolution.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=[containers[0], styled],
                elements=[
                    text_element_with_style_ref(
                        "el",
                        "page_1",
                        "container_body",
                        style_ref="style_body",
                        style_overrides={
                            "font": {"family": {"token": "font.body"}},
                            "color": {"foreground": {"value": "#abcdef"}},
                        },
                    )
                ],
            ),
            [CATALOG_BODY],
        ),
        token_catalog=token_cat,
    )

    containers, pages = _chain(["el"])
    write_case(
        "empty-catalog",
        case_id="rsm.composition.empty-catalog",
        purpose="Edge: empty style_catalog array — inline only.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[text_element("el", "page_1", "container_body", style={"font": {"size": {"value": "9pt"}}})],
            ),
            [],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "12pt"}}})
    write_case(
        "missing-inline",
        case_id="rsm.composition.missing-inline",
        purpose="Edge: catalog + inheritance without element inline overrides.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=[containers[0], styled],
                elements=[text_element_with_style_ref("el", "page_1", "container_body", style_ref="style_body")],
            ),
            [CATALOG_BODY],
        ),
    )

    containers, pages = _chain(["el"])
    write_case(
        "unused-catalog-entry",
        case_id="rsm.composition.unused-catalog-entry",
        purpose="Edge: catalog entry defined but not referenced — composition ignores it.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[text_element("el", "page_1", "container_body", style={"font": {"size": {"value": "9pt"}}})],
            ),
            [CATALOG_BODY, CATALOG_HEADING],
        ),
    )

    containers, pages = _chain(["el"])
    write_case(
        "override-catalog",
        case_id="rsm.composition.override-catalog",
        purpose="Edge: inline overrides catalog property.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=containers,
                elements=[
                    text_element_with_style_ref(
                        "el",
                        "page_1",
                        "container_body",
                        style_ref="style_heading",
                        style_overrides={"font": {"size": {"value": "24pt"}}},
                    )
                ],
            ),
            [CATALOG_HEADING],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "14pt"}}})
    write_case(
        "override-inherited",
        case_id="rsm.composition.override-inherited",
        purpose="Edge: inline overrides inherited property.",
        document=base_document(
            pages=pages,
            containers=[containers[0], styled],
            elements=[
                text_element(
                    "el",
                    "page_1",
                    "container_body",
                    style={"font": {"size": {"value": "20pt"}}},
                )
            ],
        ),
    )

    containers, pages = _chain(["el"])
    styled = with_container_style(containers[1], {"font": {"size": {"value": "16pt"}}})
    write_case(
        "inheritance-over-catalog",
        case_id="rsm.composition.inheritance-over-catalog",
        purpose="Edge: inherited property wins over catalog on same path.",
        document=with_style_catalog(
            base_document(
                pages=pages,
                containers=[containers[0], styled],
                elements=[text_element_with_style_ref("el", "page_1", "container_body", style_ref="style_body")],
            ),
            [CATALOG_BODY],
        ),
    )


if __name__ == "__main__":
    main()
