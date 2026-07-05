"""Generate Stage 3.4 RSM token resolution conformance cases."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from vde.compiler import Compiler
from vde.io.json_io import write_json
from vde.tokens.catalog import TokenCatalog

from tests.fixtures import (
    absolute_root,
    base_document,
    flow_container,
    page,
    text_element,
    with_container_style,
)

ROOT = Path(__file__).resolve().parents[3] / "conformance" / "spec-tests"
DEFAULT_CATALOG = (
    Path(__file__).resolve().parents[3] / "conformance" / "fixtures" / "token-catalogs" / "default.json"
)


def write_case(
    category: str,
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
    token_catalog: dict | None = None,
    status: str = "required",
    expect_failure: bool = False,
    expected_errors: list[str] | None = None,
) -> None:
    case_dir = ROOT / category / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    catalog = token_catalog
    if catalog is not None:
        write_json(case_dir / "token_catalog.json", catalog)
    elif (case_dir / "token_catalog.json").exists() is False and not expect_failure:
        shutil.copy(DEFAULT_CATALOG, case_dir / "token_catalog.json")

    catalog_data = None
    catalog_path = case_dir / "token_catalog.json"
    if catalog_path.exists():
        catalog_data = json.loads(catalog_path.read_text(encoding="utf-8"))

    result = Compiler().compile(document, target="rsm", token_catalog=catalog_data)
    errors = [e.code for stage in result.report.stages for e in stage.errors]

    if expect_failure:
        manifest = {
            "id": case_id,
            "category": category,
            "rfc": ["RFC-001", "RFC-002", "RFC-003"],
            "purpose": purpose,
            "expected_ir": "RSM",
            "status": status,
            "expect_failure": True,
            "expected_errors": expected_errors or [],
            "token_catalog": "token_catalog.json" if catalog_path.exists() else None,
        }
        (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if result.output is not None:
            raise RuntimeError(f"Expected failure for {case_id}, but compile succeeded")
        if expected_errors and not (set(expected_errors) & set(errors)):
            raise RuntimeError(f"Expected {expected_errors}, got {errors}")
        print(f"Wrote failure case {category}/{case_name}")
        return

    if result.output is None:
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
        "token_catalog": "token_catalog.json" if catalog_path.exists() else None,
    }
    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    llt = Compiler().compile(document, target="llt").output
    if llt is not None:
        write_json(case_dir / "expected_llt.json", llt)

    print(f"Wrote {category}/{case_name}")


def main() -> None:
    body = flow_container("container_body", "page_1", "container_root", child_elements=["el_token"])
    root = absolute_root()
    root["child_container_ids"] = ["container_body"]
    write_case(
        "rsm/tokens",
        "single-token",
        case_id="rsm.tokens.single-token",
        purpose="Single token reference resolves to concrete value.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "font.body"}}},
                )
            ],
        ),
    )

    write_case(
        "rsm/tokens",
        "nested-token",
        case_id="rsm.tokens.nested-token",
        purpose="Token alias chain resolves transitively.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"token": "PrimaryText"}}},
                )
            ],
        ),
    )

    write_case(
        "rsm/tokens",
        "multiple-tokens",
        case_id="rsm.tokens.multiple-tokens",
        purpose="Multiple token references in one element all resolve.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={
                        "font": {
                            "family": {"token": "font.body"},
                            "size": {"token": "HeadingLarge"},
                        },
                        "color": {"foreground": {"token": "text.primary"}},
                    },
                )
            ],
        ),
    )

    styled_body = with_container_style(
        body,
        {"color": {"foreground": {"token": "text.primary"}}},
    )
    write_case(
        "rsm/tokens",
        "override-after-token",
        case_id="rsm.tokens.override-after-token",
        purpose="Local property override wins after inherited token resolves.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, styled_body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"color": {"foreground": {"value": "#ff0000"}}},
                )
            ],
        ),
    )

    write_case(
        "rsm/tokens",
        "token-on-element",
        case_id="rsm.tokens.token-on-element",
        purpose="Token reference on element inline style resolves.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"size": {"token": "font.heading"}}},
                )
            ],
        ),
    )

    container_style = with_container_style(
        flow_container("container_body", "page_1", "container_root", child_elements=["el_token"]),
        {"font": {"family": {"token": "font.body"}}},
    )
    write_case(
        "rsm/tokens",
        "token-on-container",
        case_id="rsm.tokens.token-on-container",
        purpose="Token on container extensions.style resolves after inheritance.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, container_style],
            elements=[text_element("el_token", "page_1", "container_body", style={})],
        ),
    )

    write_case(
        "rsm/tokens",
        "token-referencing-token",
        case_id="rsm.tokens.token-referencing-token",
        purpose="Token definition references another token before resolving to value.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"size": {"token": "font.heading"}}},
                )
            ],
        ),
    )

    write_case(
        "rsm/tokens",
        "unused-token",
        case_id="rsm.tokens.unused-token",
        purpose="Unused catalog token produces STYLE_UNUSED_TOKEN warning only.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "font.body"}}},
                )
            ],
        ),
    )

    write_case(
        "rsm/tokens",
        "unknown-token",
        case_id="rsm.tokens.unknown-token",
        purpose="Missing token produces STYLE_UNKNOWN_TOKEN error — no fallback.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "MissingToken"}}},
                )
            ],
        ),
        expect_failure=True,
        expected_errors=["STYLE_UNKNOWN_TOKEN"],
    )

    cycle_catalog = {
        "catalog_id": "cycle",
        "tokens": {
            "TokenA": {"token": "TokenB"},
            "TokenB": {"token": "TokenA"},
        },
    }
    write_case(
        "rsm/tokens",
        "token-cycle",
        case_id="rsm.tokens.token-cycle",
        purpose="Token alias cycle produces STYLE_TOKEN_CYCLE error.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "TokenA"}}},
                )
            ],
        ),
        token_catalog=cycle_catalog,
        expect_failure=True,
        expected_errors=["STYLE_TOKEN_CYCLE"],
    )

    broken_catalog = {
        "catalog_id": "broken-alias",
        "tokens": {
            "Known": {"token": "MissingAlias"},
        },
    }
    write_case(
        "rsm/tokens",
        "broken-token-alias",
        case_id="rsm.tokens.broken-token-alias",
        purpose="Token alias to unknown name fails catalog validation.",
        document=base_document(
            pages=[page("page_1", "container_root")],
            containers=[root, body],
            elements=[
                text_element(
                    "el_token",
                    "page_1",
                    "container_body",
                    style={"font": {"family": {"token": "Known"}}},
                )
            ],
        ),
        token_catalog=broken_catalog,
        expect_failure=True,
        expected_errors=["STYLE_UNKNOWN_TOKEN"],
    )


if __name__ == "__main__":
    main()
