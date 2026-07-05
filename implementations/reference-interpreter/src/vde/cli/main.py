"""VDE command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vde.cli.inspect import render_llt_tree, render_rsm_inheritance_tree
from vde.cli.snapshot import default_snapshot_dir, write_snapshot
from vde.compiler import STAGE_ORDER, Compiler
from vde.io.json_io import canonical_dumps, load_json, write_json


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vde", description="Visual Document Engine compiler")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate a document (RFC-001)")
    validate_parser.add_argument("document", type=Path)
    validate_parser.add_argument("--report", type=Path, help="Write diagnostics JSON to file")

    normalize_parser = subparsers.add_parser("normalize", help="Validate and emit normalized document")
    normalize_parser.add_argument("document", type=Path)
    normalize_parser.add_argument("-o", "--output", type=Path, help="Output path (default: stdout)")
    normalize_parser.add_argument("--report", type=Path, help="Write diagnostics JSON to file")

    compile_parser = subparsers.add_parser("compile", help="Compile document to an IR stage")
    compile_parser.add_argument("document", type=Path)
    compile_parser.add_argument(
        "--stage",
        required=True,
        choices=[s for s in STAGE_ORDER if s != "document"] + ["document"],
        help="Target pipeline stage",
    )
    compile_parser.add_argument("-o", "--output", type=Path, help="Output path (default: stdout)")
    compile_parser.add_argument("--report", type=Path, help="Write diagnostics JSON to file")
    compile_parser.add_argument("--verbose", action="store_true", help="Print stage diagnostics summary")
    compile_parser.add_argument(
        "--debug-style-origins",
        action="store_true",
        help="Include style_origin debug metadata in RSM output (non-golden)",
    )
    compile_parser.add_argument(
        "--debug-composition-trace",
        action="store_true",
        help="Include composition_trace debug metadata (non-golden; snapshot writes composition_trace.json)",
    )
    compile_parser.add_argument(
        "--debug-token-provenance",
        action="store_true",
        help="Include token_provenance debug metadata in RSM output (non-golden)",
    )
    compile_parser.add_argument(
        "--token-catalog",
        type=Path,
        help="External token catalog JSON (Stage 3.4 — required when style uses tokens)",
    )

    inspect_parser = subparsers.add_parser("inspect", help="Inspect compiler IR output")
    inspect_parser.add_argument("document", type=Path)
    inspect_parser.add_argument(
        "--stage",
        default="llt",
        choices=list(STAGE_ORDER),
        help="Pipeline stage to inspect (default: llt)",
    )

    snapshot_parser = subparsers.add_parser(
        "snapshot",
        help="Write full compiler snapshot directory (document → IRs + report)",
    )
    snapshot_parser.add_argument("document", type=Path)
    snapshot_parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output directory (default: snapshot/ beside document)",
    )
    snapshot_parser.add_argument(
        "--debug-composition-trace",
        action="store_true",
        help="Write composition_trace.json to snapshot (debug only)",
    )

    args = parser.parse_args(argv)
    raw_bytes = args.document.read_bytes()
    document = json.loads(raw_bytes.decode("utf-8"))
    compiler = Compiler(raw_bytes=raw_bytes)

    if args.command == "validate":
        report = compiler.validate(document)
        _write_report(args.report, report.to_dict())
        if not report.ok:
            _print_errors(report)
            return 1
        print("PASS")
        return 0

    if args.command == "normalize":
        result = compiler.normalize(document)
        _write_report(args.report, result.report.to_dict())
        if result.output is None:
            _print_errors(result.report)
            return 1
        _write_output(args.output, result.output)
        return 0

    if args.command == "compile":
        token_catalog = None
        catalog_path = getattr(args, "token_catalog", None)
        if catalog_path is not None:
            token_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        result = compiler.compile(
            document,
            target=args.stage,
            debug_style_origins=getattr(args, "debug_style_origins", False),
            debug_token_provenance=getattr(args, "debug_token_provenance", False),
            debug_composition_trace=getattr(args, "debug_composition_trace", False),
            token_catalog=token_catalog,
        )
        _write_report(getattr(args, "report", None), result.report.to_dict())
        if result.output is None:
            _print_errors(result.report)
            return 1
        if getattr(args, "verbose", False):
            _print_stage_summary(result)
        _write_output(getattr(args, "output", None), result.output)
        return 0

    if args.command == "inspect":
        target = args.stage
        if target == "document":
            result = compiler.normalize(document)
        else:
            result = compiler.compile(document, target=target)
        if result.output is None:
            _print_errors(result.report)
            return 1
        if target == "llt":
            print(render_llt_tree(result.output))
        elif target == "rsm":
            print(
                render_rsm_inheritance_tree(
                    document=result.artifacts.get("normalized_document", document),
                    llt=result.artifacts["llt"],
                    rsm=result.output,
                )
            )
        else:
            print(json.dumps(result.report.to_dict(), indent=2))
        return 0

    if args.command == "snapshot":
        out_dir = args.output if args.output is not None else default_snapshot_dir(args.document)
        code = write_snapshot(
            document,
            output_dir=out_dir,
            raw_bytes=raw_bytes,
            debug_composition_trace=getattr(args, "debug_composition_trace", False),
        )
        print(str(out_dir.resolve()))
        return code

    return 2


def _write_report(path: Path | None, data: dict) -> None:
    if path is None:
        return
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _write_output(path: Path | None, data: object) -> None:
    if path is None:
        sys.stdout.write(canonical_dumps(data) + "\n")
    else:
        write_json(path, data)


def _print_errors(report) -> None:
    for stage in report.stages:
        for error in stage.errors:
            location = error.location.get("path", "")
            prefix = f"{error.code}"
            if location:
                prefix = f"{error.code} at {location}"
            print(f"ERROR: {prefix}: {error.message}", file=sys.stderr)


def _print_stage_summary(result) -> None:
    for stage_diag in result.report.stages:
        if stage_diag.stage != result.stage:
            continue
        print(f"Stage {stage_diag.stage}", file=sys.stderr)
        if stage_diag.stats:
            for key, value in stage_diag.stats.items():
                label = key.replace("_", " ")
                print(f"  {label}: {value}", file=sys.stderr)
        print(f"  warnings: {len(stage_diag.warnings)}", file=sys.stderr)
        if stage_diag.input_hash:
            print(f"  input_hash: {stage_diag.input_hash}", file=sys.stderr)
        if stage_diag.output_hash:
            print(f"  output_hash: {stage_diag.output_hash}", file=sys.stderr)
        print(f"  elapsed_ms: {round(stage_diag.timing_ms, 3)}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
