"""Write a full compiler snapshot directory for debugging."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vde import __version__ as COMPILER_VERSION
from vde.compiler import Compiler
from vde.diagnostics import hash_canonical
from vde.io.json_io import write_json
from vde.models.ir_manifest import LLT_STAGE_VERSION, RSM_STAGE_VERSION, SPECIFICATION_VERSION


def write_snapshot(
    document: dict[str, Any],
    *,
    output_dir: Path,
    raw_bytes: bytes | None = None,
    debug_composition_trace: bool = False,
) -> int:
    """
    Write snapshot/ with source, normalized, every IR stage, manifest.json, and report.json.

    Unimplemented stages receive a placeholder JSON explaining status.
    Returns CLI exit code (0 = partial or full success, 1 = document/llt failure).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    compiler = Compiler(raw_bytes=raw_bytes)

    (output_dir / "document.json").write_text(
        json.dumps(document, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    report_stages: list[dict[str, Any]] = []
    artifacts: dict[str, Any] = {"document": document}
    exit_code = 0
    checksums: dict[str, str | None] = {"document": hash_canonical(document)}

    doc_result = compiler._document_stage.execute(document)
    report_stages.append(doc_result.diagnostics.to_dict())
    if doc_result.output is None:
        _write_report(output_dir, report_stages, checksums, valid=False)
        return 1

    normalized = doc_result.output
    artifacts["normalized_document"] = normalized
    write_json(output_dir / "normalized.json", normalized)
    checksums["normalized"] = hash_canonical(normalized)

    llt_result = compiler._llt_stage.execute(normalized)
    report_stages.append(llt_result.diagnostics.to_dict())
    if llt_result.output is None:
        _write_report(output_dir, report_stages, checksums, valid=False)
        return 1

    artifacts["llt"] = llt_result.output
    write_json(output_dir / "llt.json", llt_result.output)
    checksums["llt"] = hash_canonical(llt_result.output)

    rsm_result = compiler._rsm_stage.execute(
        {
            "document": normalized,
            "llt": llt_result.output,
            "debug_composition_trace": debug_composition_trace,
        }
    )
    report_stages.append(rsm_result.diagnostics.to_dict())
    if rsm_result.output is not None:
        write_json(output_dir / "rsm.json", rsm_result.output)
        artifacts["rsm"] = rsm_result.output
        checksums["rsm"] = hash_canonical(rsm_result.output)
        trace = rsm_result.diagnostics.stats.get("composition_trace")
        if isinstance(trace, dict) and trace:
            write_json(output_dir / "composition_trace.json", trace)
    else:
        exit_code = 1
        _write_placeholder(output_dir / "rsm.json", "rsm", "Stage 3 RSM build failed — see report.json")
        checksums["rsm"] = None

    for stage_name, filename in [
        ("rsmo", "rsmo.json"),
        ("rcm", "rcm.json"),
        ("rgm", "rgm.json"),
        ("rm", "rm.json"),
    ]:
        path = output_dir / filename
        _write_placeholder(
            path,
            stage_name,
            f"Stage '{stage_name}' is not yet implemented in the reference interpreter.",
        )
        checksums[stage_name] = None

    manifest = {
        "snapshot_version": "1.0.0",
        "specification_version": SPECIFICATION_VERSION,
        "compiler_version": COMPILER_VERSION,
        "stage_versions": {
            "document": "1.0.0",
            "llt": LLT_STAGE_VERSION,
            "rsm": RSM_STAGE_VERSION,
            "rsmo": None,
            "rcm": None,
            "rgm": None,
            "rm": None,
        },
        "checksums": checksums,
        "diagnostics_summary": {
            "valid": exit_code == 0,
            "stages": [
                {
                    "stage": stage["stage"],
                    "ok": stage["ok"],
                    "errors": len(stage.get("errors", [])),
                    "warnings": len(stage.get("warnings", [])),
                    "stats": stage.get("stats", {}),
                }
                for stage in report_stages
            ],
        },
        "artifacts": sorted(checksums.keys()),
    }
    write_json(output_dir / "manifest.json", manifest)

    _write_report(output_dir, report_stages, checksums, valid=exit_code == 0)
    return exit_code


def _write_report(
    output_dir: Path,
    report_stages: list[dict[str, Any]],
    checksums: dict[str, str | None],
    *,
    valid: bool,
) -> None:
    write_json(
        output_dir / "report.json",
        {
            "valid": valid,
            "stages": report_stages,
            "checksums": checksums,
            "artifacts_written": sorted(p.name for p in output_dir.iterdir() if p.is_file()),
        },
    )


def _write_placeholder(path: Path, stage: str, message: str) -> None:
    write_json(
        path,
        {
            "status": "not_implemented",
            "stage": stage,
            "message": message,
        },
    )


def default_snapshot_dir(document_path: Path) -> Path:
    return document_path.parent / "snapshot"
