# VDE Compiler Development Guide

> **Effective:** 2026-07-05  
> **Audience:** Every contributor implementing the reference interpreter or an alternate VDE compiler  
> **Authority:** Implements [COMPILER_ENGINEER.md](../COMPILER_ENGINEER.md) and Phase 0 [Engineering Principles](../../specification/phase-0/00-engineering-principles.md)

This document is the **implementation discipline** for the compiler pipeline — the operational equivalent of Phase 0 engineering principles.

---

## Core rules

1. **Never skip stages.** Document → LLT → RSM → RSMo → RCM → RGM → RM. No shortcuts to Render Model or PDF.
2. **Never mutate previous IRs.** Each stage reads prior artifacts and produces a new immutable output.
3. **Every stage is a pure function.** Same input → same output. No global state, no side effects.
4. **Every stage has golden tests.** Byte-identical canonical JSON is the primary conformance gate.
5. **Every stage has deterministic output.** Canonical serialization per RFC-001 §12; no timestamps in goldens.
6. **Every stage has diagnostics.** Errors, warnings, info, timing, input/output hashes, stage-specific stats.
7. **Every stage owns one responsibility.** If a stage computes geometry, styles, and hierarchy, it is wrong.
8. **Every stage may only consume the immediately preceding IR** (plus the normalized document where the RFC explicitly requires document-level fields). Stage 2 (LLT) consumes **normalized document only**.

9. **Every bug must first become a conformance test, then be fixed.** Never the other way around. This is how compilers, browser engines, and databases stay reliable over time.

10. **An implementation may be more restrictive than the specification, but never more permissive without an ADR.** The reference interpreter must not accidentally become the specification.

---

## Three independent gates

| Gate | Artifact |
|------|----------|
| Specification correctness | RFCs |
| Implementation correctness | Stage acceptance review |
| Conformance correctness | Golden tests in `conformance/spec-tests/` |

These gates must remain **independent**. Do not skip acceptance review because tests pass, or skip tests because the RFC "looks implemented."

---

## Stage gate policy

> **No stage may be implemented until the previous stage has passed an acceptance review against its RFC and has a stable conformance suite.**

| Stage | RFC | Status |
|-------|-----|--------|
| 1 Document | RFC-001 | **Frozen** |
| 2 LLT | RFC-002 | **Frozen** — [acceptance review](./STAGE2_ACCEPTANCE_REVIEW.md), [ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md) |
| 2.5 LLT conformance | — | Complete — [exit criteria](./STAGE2_5_EXIT_CRITERIA.md) |
| 3 RSM | RFC-003 | **Not started** — development on `stage3-rsm` after freeze |
| 4+ | RFC-004–006 | Not authorized |

**Feature complete** means: no new functionality; only bug fixes, conformance improvements, and performance improvements.

---

## Reference interpreter layout

```
implementations/reference-interpreter/src/vde/
├── stages/stageN_*.py      One file per pipeline stage
├── validators/             Stage-specific validation (RFC + LLT-* rules)
├── models/ir_manifest.py   Deterministic IR header on every artifact
├── diagnostics/            Error model + stage timing/hashes/stats
├── io/json_io.py           Canonical JSON (RFC-001 §12)
└── cli/                    validate, normalize, compile, inspect
```

---

## IR manifest (all stages)

Every generated IR includes a deterministic `manifest` object:

```json
{
  "ir_type": "LLT",
  "ir_version": "1.0.0",
  "stage_version": "2.0.0",
  "generated_by": "reference-interpreter",
  "source_schema": "1.0.0",
  "compiler_version": "0.1.0",
  "specification_version": "1.0",
  "checksum": "<sha256 of normalized source>",
  "generated_at": null
}
```

`stage_version` tracks the **implementation** of a pipeline stage independently from `specification_version` and `ir_version`.

`generated_at` is null in goldens to preserve byte-identical output. `specification_version` ties each IR to the normative spec release.

---

## Real-world fixtures

Collect anonymized production documents under `conformance/fixtures/`:

```
conformance/fixtures/
  myopip/
  invoices/
  certificates/
  lab_reports/
```

Promote fixtures to `spec-tests/` cases as they are validated. Do not wait for renderers to exist.

---

## Conformance suite

Each case under `conformance/spec-tests/` includes:

| File | Purpose |
|------|---------|
| `source.json` | RFC-001 document input |
| `manifest.json` | Case metadata (id, RFCs, purpose, expected IR) |
| `expected_normalized.json` | Stage 1 golden (when applicable) |
| `expected_llt.json` | Stage 2 golden (when applicable) |

Organize cases by **behavior**, not chronology. See [STAGE2_ACCEPTANCE_REVIEW.md](./STAGE2_ACCEPTANCE_REVIEW.md) for the target taxonomy.

---

## When to stop and propose an ADR

- Specification is silent on required behavior
- Implementation requires a field or algorithm not in the RFC
- Two RFC sections contradict each other
- You need to change frozen RFC semantics

Do not silently encode assumptions in code. Document them in an ADR or conformance manifest.

---

## Related

- [COMPILER_ENGINEER.md](../COMPILER_ENGINEER.md)
- [CONFORMANCE.md](../../specification/CONFORMANCE.md)
- [STAGE2_ACCEPTANCE_REVIEW.md](./STAGE2_ACCEPTANCE_REVIEW.md)
- [STAGE2_5_EXIT_CRITERIA.md](./STAGE2_5_EXIT_CRITERIA.md)
- [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
