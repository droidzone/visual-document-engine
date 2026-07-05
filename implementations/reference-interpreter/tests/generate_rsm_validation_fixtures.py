"""Generate Stage 3.6 RSM validation conformance cases."""

from __future__ import annotations

import json
from pathlib import Path

from vde.compiler import Compiler
from vde.io.json_io import write_json

from tests.fixtures import absolute_root, base_document, flow_container, page, text_element

ROOT = Path(__file__).resolve().parents[3] / "conformance" / "spec-tests" / "rsm" / "validation"


def write_success_case(
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
) -> None:
    case_dir = ROOT / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    result = Compiler().compile(document, target="rsm")
    if result.output is None:
        errors = [e.code for stage in result.report.stages for e in stage.errors]
        raise RuntimeError(f"Expected success for {case_id}, got {errors}")

    write_json(case_dir / "expected_rsm.json", result.output)
    llt = Compiler().compile(document, target="llt").output
    if llt is not None:
        write_json(case_dir / "expected_llt.json", llt)

    manifest = {
        "id": case_id,
        "category": "rsm/validation",
        "rfc": ["RFC-001", "RFC-002", "RFC-003"],
        "purpose": purpose,
        "expected_ir": "RSM",
        "stages": {"llt": "expected_llt.json", "rsm": "expected_rsm.json"},
        "status": "required",
    }
    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote success case validation/{case_name}")


def write_failure_case(
    case_name: str,
    *,
    case_id: str,
    purpose: str,
    document: dict,
    expected_errors: list[str],
) -> None:
    case_dir = ROOT / case_name
    case_dir.mkdir(parents=True, exist_ok=True)
    (case_dir / "source.json").write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")

    result = Compiler().compile(document, target="rsm")
    errors = [e.code for stage in result.report.stages for e in stage.errors]
    if result.output is not None:
        raise RuntimeError(f"Expected failure for {case_id}, but compile succeeded")
    if not (set(expected_errors) & set(errors)):
        raise RuntimeError(f"Expected {expected_errors}, got {errors}")

    manifest = {
        "id": case_id,
        "category": "rsm/validation",
        "rfc": ["RFC-001", "RFC-002", "RFC-003"],
        "purpose": purpose,
        "expected_ir": "RSM",
        "status": "required",
        "expect_failure": True,
        "expected_errors": expected_errors,
    }
    (case_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote failure case validation/{case_name}")


def _base_layout() -> tuple[list, list, list]:
    body = flow_container("container_body", "page_1", "container_root", child_elements=["el_target"])
    root = absolute_root()
    root["child_container_ids"] = ["container_body"]
    return [page("page_1", "container_root")], [root, body], [
        text_element("el_target", "page_1", "container_body")
    ]


def main() -> None:
    pages, containers, elements = _base_layout()
    write_success_case(
        "valid-resolved-style",
        case_id="rsm.validation.valid-resolved-style",
        purpose="Fully resolved style with valid opacity and font values passes Stage 3.6 validation.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={
                        "font": {"size": {"value": "12pt"}, "weight": {"value": "bold"}},
                        "effects": {"opacity": {"value": "0.75"}},
                    },
                )
            ],
        ),
    )

    write_failure_case(
        "unknown-property-section",
        case_id="rsm.validation.unknown-property-section",
        purpose="Unknown top-level style section produces STYLE_UNKNOWN_PROPERTY.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={"layout_in_style": {"foo": {"value": "bar"}}},
                )
            ],
        ),
        expected_errors=["STYLE_UNKNOWN_PROPERTY"],
    )

    write_failure_case(
        "forbidden-geometry-key",
        case_id="rsm.validation.forbidden-geometry-key",
        purpose="Geometry keys in style produce STYLE_UNKNOWN_PROPERTY.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={"x": {"value": "1pt"}},
                )
            ],
        ),
        expected_errors=["STYLE_UNKNOWN_PROPERTY"],
    )

    write_failure_case(
        "invalid-opacity",
        case_id="rsm.validation.invalid-opacity",
        purpose="Opacity outside [0,1] produces STYLE_INVALID_VALUE without repair.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={"effects": {"opacity": {"value": "-1"}}},
                )
            ],
        ),
        expected_errors=["STYLE_INVALID_VALUE"],
    )

    write_failure_case(
        "invalid-font-size",
        case_id="rsm.validation.invalid-font-size",
        purpose="Negative font size produces STYLE_INVALID_VALUE without clamping.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={"font": {"size": {"value": "-4pt"}}},
                )
            ],
        ),
        expected_errors=["STYLE_INVALID_VALUE"],
    )

    write_failure_case(
        "invalid-font-weight",
        case_id="rsm.validation.invalid-font-weight",
        purpose="Unknown font weight produces STYLE_INVALID_VALUE.",
        document=base_document(
            pages=pages,
            containers=containers,
            elements=[
                text_element(
                    "el_target",
                    "page_1",
                    "container_body",
                    style={"font": {"weight": {"value": "heavy"}}},
                )
            ],
        ),
        expected_errors=["STYLE_INVALID_VALUE"],
    )


if __name__ == "__main__":
    main()
