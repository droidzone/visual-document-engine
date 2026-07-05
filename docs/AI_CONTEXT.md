# VDE — AI Context Summary

> **Last updated:** 2026-07-05  
> **Purpose:** Onboarding snapshot for AI and human contributors. Read [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md) before any implementation work.

---

## Repository layout

```
visual-document-engine/
├── docs/                          # Contributor guides, roadmap, AI context
├── specification/                 # Normative spec (Phase 0, RFCs, validation)
├── implementations/
│   ├── reference-interpreter/
│   └── spec-validator/
├── conformance/
│   ├── spec-tests/
│   └── golden/
├── tools/
└── scripts/
```

---

## What this project is

**Visual Document Engine (VDE)** is an independent **document compiler** — not a PDF library. It transforms versioned JSON documents through immutable intermediate representations (IRs) into a **Render Model**, which backend renderers consume.

Legacy MyOPIP visual builder docs live at `docs/visual-builder-theme/` (outside this repo). VDE specification lives under `specification/`; implementation projects under `implementations/` and `conformance/`.

**Specification version ≠ software version.** VDE Specification **v1.0 is COMPLETE**. No implementation code ships yet.

---

## What we have built (specification phase — complete)

### Phase 0 — Foundation (frozen, ADR-011)

Documents 00–16: engineering principles, glossary (vocabulary freeze), architecture overview, invariants, error model, lifecycle, templates. Entry: [phase-0/README.md](../specification/phase-0/README.md).

### Semantic RFCs (RFC-001–006, all Accepted)

| RFC | Output | Role |
|-----|--------|------|
| RFC-001 | Document JSON | Persisted source model; MyOPIP migration §15 |
| RFC-002 | **LLT** (IR-1) | Logical layout hierarchy — owns structure |
| RFC-003 | **RSM** (IR-2) | Resolved appearance map |
| RFC-004 | **RSMo** (IR-3) | Spatial annotation (spaces, stacking, clips) |
| RFC-005 | **RCM** (IR-4) | Constraint vocabulary — no solving |
| RFC-006 | **Render Model / RM** (IR-6) | Final renderer-independent draw snapshot |

**IR-5 RGM** (Resolved Geometry Model) is embedded in RM interchange; produced by implementation between RCM and RM.

### Architecture validation (complete)

Nine validations documented before RFC-006: data-flow walkthrough (real prescription), ownership matrix, transformation matrix, traceability matrix, immutability/extension/error/complexity audits. Gate: [architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md](../specification/architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md).

### Canonical overview docs

- [SPECIFICATION.md](../specification/SPECIFICATION.md) — v1.0 manifest
- [PIPELINE_SPECIFICATION.md](../specification/PIPELINE_SPECIFICATION.md) — per-stage pipeline reference
- [ARCHITECTURE_CONSISTENCY_REVIEW.md](../specification/ARCHITECTURE_CONSISTENCY_REVIEW.md) — RFC-001–005 coherence review
- [CONFORMANCE.md](../specification/CONFORMANCE.md) — compiler + renderer conformance levels
- [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md) — implementation role and rules
- [IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md) — execution order

### Implementation scaffolding (README only — no code)

| Path | Purpose |
|------|---------|
| `implementations/spec-validator/` | Step 1: validate + normalize documents |
| `implementations/reference-interpreter/` | Step 2: pure IR stage functions + inspect/diff CLI |
| `conformance/` | Step 5: golden IR test suite (`spec-tests/001-minimal/` seeded) |

### Distribution zips (may be stale vs latest docs)

- `specification/VDE-architecture-validation.zip`
- `specification/VDE-specification-v1.0.zip`
- `specification/VDE-RFC-006-render-model.zip`

---

## Compiler pipeline (normative)

```
Source Document (RFC-001)
    ↓
IR-1  LLT          RFC-002
IR-2  RSM          RFC-003
IR-3  RSMo         RFC-004
IR-4  RCM          RFC-005
    ↓  constraint resolution (implementation)
IR-5  RGM          embedded in RM / ADR-012
IR-6  Render Model RFC-006  →  render_model.json
    ↓
Backend Render Tree   (NOT spec — per renderer)
    ↓
Renderer → PDF / HTML / SVG
```

**Principles:** LLT owns hierarchy. RSM/RSMo/RCM annotate without mutating prior IRs. All IRs immutable and deterministic. Debug **Render Model**, not pixels.

---

## Key architectural decisions (ADRs)

| ADR | Decision |
|-----|----------|
| ADR-001 | Shared IR before rendering (now clarified as Render Model) |
| ADR-004 | Pipeline never mutates input documents |
| ADR-006 | Layered single-responsibility pipeline |
| ADR-007 | Deterministic rendering; golden tests |
| ADR-011 | Phase 0 v1.0 frozen |
| ADR-012 | IR pipeline freeze; RFC-001–005 frozen; IR terminology |
| ADR-013 | VDE Specification v1.0 architecture freeze |
| ADR-014 | Reference interpreter + golden IR tests before renderers |
| ADR-015 | **Render Model (IR-6)** vs **backend render tree** — spec ends at RM |
| ADR-016 | **Spec v1.0 complete**; validator before interpreter; compiler engineer role |

**Rule:** Architecture changes after freeze require an **ADR**, not informal discussion. RFC numbers 001–015 are fixed.

### Pivotal renames

- **IDR → IR** (Intermediate Representation)
- **Geometry Engine → Spatial Model** (RFC-004)
- **Constraint Solver → Constraint Model** (RFC-005)
- **Render Tree → Render Model** (RFC-006 / IR-6) — backend render trees are renderer-internal

### Conformance model

- **Primary CI gate:** golden IR JSON byte-match (`conformance/golden/`), not PDF equality
- **Compiler Level 3:** identical IR-1…IR-6 vs reference interpreter
- **Renderers:** dumb RM consumers; declare Render Capabilities

---

## Current bugs / active fixes

**VDE:** No implementation code exists yet — **no VDE runtime bugs to fix.** Work is specification + scaffolding only.

**Known spec follow-ups (not bugs — deferred to implementation/ADR):**

- RGM schema normative detail (embedded in RFC-006 v1.0.0; may extract to ADR-017+)
- Canonical JSON policy for golden byte-comparison (ADR-017 planned)
- RFC-009 binding evaluation contract (RM consumes resolved content)
- Canvas-mode fixed `y` vs `flow_sequence` resolution policy (MyOPIP migration tension — implementation decision)
- Golden files in `conformance/golden/001-minimal/` are **pending** reference interpreter

**MyOPIP / vuemyopip:** Separate legacy Vue/Django app — not part of VDE implementation. Do not conflate unless explicitly tasked on migration.

---

## AI operating instructions (mandatory)

> **The specification is normative. Faithfully implement it. If the specification appears incomplete or contradictory, stop and propose an ADR. Do not invent architecture.**

1. Read [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md) at session start
2. Implement only the assigned stage; pure functions Input → Output
3. Never skip validation; never mutate IRs; never add renderer logic to compiler
4. Never redefine glossary terms; never change frozen RFC semantics without ADR
5. Do not modify MyOPIP/vuemyopip production code unless explicitly requested

---

## Next steps (implementation order)

| Step | Project | Status |
|------|---------|--------|
| ✅ | VDE Specification v1.0 | **Complete** |
| **→ 1** | **implementations/spec-validator** | **Next** — Document → validate → normalize → PASS/FAIL |
| 2 | implementations/reference-interpreter | Pure stages: `vde build-llt` … `vde build-rm` |
| 3 | IR Inspector | `vde inspect doc.json` |
| 4 | IR Diff | `vde diff old.rm.json new.rm.json` |
| 5 | conformance | Populate golden IRs; CI gate |
| 6 | ReportLab renderer | `for node in render_model: draw(node)` |
| 7–8 | HTML, SVG renderers | Same RM input |
| 9 | Vue editor + Django/FastAPI adapters | Editor mutates Document only |

**Stop writing semantic RFCs** until implementation proves a gap.

---

## Quick navigation

| Need | Path |
|------|------|
| Start here | [README.md](../README.md) |
| Spec manifest | [SPECIFICATION.md](../specification/SPECIFICATION.md) |
| RFC index | [rfcs/README.md](../specification/rfcs/README.md) |
| ADR index | [phase-0/09-adr-index.md](../specification/phase-0/09-adr-index.md) |
| Real document example | [single-page-prescription.json](../specification/rfcs/RFC-001-document-schema/examples/single-page-prescription.json) |
| RM example | [minimal.render_model.json](../specification/rfcs/RFC-006-render-model/examples/minimal.render_model.json) |
| Legacy MyOPIP reference | [docs/visual-builder-theme/AI_REFERENCE.md](../visual-builder-theme/AI_REFERENCE.md) |

---

## One-line status

**VDE is a complete document-compiler specification (RFC-001–006, ADR-001–016) awaiting its first code: the spec validator, then the reference interpreter, then golden IR conformance, then renderers.**
