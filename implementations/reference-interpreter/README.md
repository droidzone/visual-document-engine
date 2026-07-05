# VDE Reference Interpreter

> **Status:** Stage 2 **feature complete** (RFC-002 LLT) — [acceptance review](../../docs/development/STAGE2_ACCEPTANCE_REVIEW.md)  
> **Next:** Stage 2.5 conformance expansion (25–30 LLT cases) — **Stage 3 not authorized**

---

## Layout

```text
reference-interpreter/
├── pyproject.toml
├── src/vde/
│   ├── compiler.py
│   ├── stages/
│   │   ├── stage1_document.py   ✅ validate + normalize
│   │   ├── stage2_llt.py        ✅ Logical Layout Tree
│   │   └── stage3…7             ⏳ stubs
│   ├── stages/llt/              LLT builder + nesting matrix
│   ├── validators/              RFC-001 + LLT validation
│   ├── models/ir_manifest.py    IR header (deterministic)
│   ├── diagnostics/
│   └── cli/                     validate, normalize, compile, inspect
├── tests/
└── examples/
```

---

## Install

```bash
cd implementations/reference-interpreter
pip install -e ".[dev]"
pytest
```

---

## CLI

```bash
vde validate document.json
vde normalize document.json -o normalized_document.json
vde compile --stage=llt document.json -o llt.json
vde compile --stage=llt document.json --verbose --report report.json
vde inspect document.json --stage=llt
```

---

## Stage 2 — LLT (RFC-002)

```
Normalized Document
    ↓  hierarchy only — no geometry, styles, constraints
Logical Layout Tree (llt.json)
```

Every LLT includes a deterministic **IR manifest** (`ir_type`, `checksum`, etc.). `generated_at` is null for byte-identical golden output.

Stage 2 validation codes include `LLT-001`…`LLT-008` and RFC-002 `LAYOUT_*` rules.

---

## Conformance

Golden tests live under `conformance/spec-tests/`:

| Case | Exercises |
|------|-----------|
| 001-minimal | Smallest valid document → LLT |
| 002-empty-page | Empty root container |
| 003-single-container | Single flow container |
| 004-overlay-container | Overlay + body flow |
| 005-nested-containers | Flow → absolute nesting |
| 006-multiple-pages | Per-page LLT roots |
| 007-group | `group_ref` metadata |
| 008-invalid-cycle | Rejected (VAL-006) |
| 009-invalid-parent | Overlay in flow (LAYOUT_INVALID_NESTING) |
| 010-order-preservation | `flow_sequence` ordering |

Each passing case has `source.json` + `expected_llt.json`.

---

## Next step

**Do not begin Stage 3 (RSM)** until LLT is reviewed and the conformance corpus is expanded (target: 20–30 LLT cases).

---

## Related

- [RFC-002 LLT](../../specification/rfcs/RFC-002-layout-model/)
- [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md)
- [conformance/](../../conformance/)
