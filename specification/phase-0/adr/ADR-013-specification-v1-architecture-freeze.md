# ADR-013: VDE Specification v1.0 and Architecture Freeze

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Supersedes** | Partial clarification of ADR-012 §1 (IR numbering) |

## Context

RFC-001 through RFC-005 and Architecture Validation are complete. The project has transitioned from designing **architecture** to designing **executable specification**.

The pipeline is a **compiler**, not a document library:

```
Source Document → IR-1 … IR-6 → Backend Renderer
```

Architecture exploration MUST stop. Further architecture changes consume contributor attention without increasing conformance surface. Industry precedents (LLVM IR, browser DOM/CSSOM/layout/paint trees, C++ standard) separate **specification version** from **implementation version**.

Architecture Validation confirmed RFC-001–005 form a complete semantic core. RFC-005 is **Accepted** and joins the freeze.

## Decision

### 1. Declare VDE Specification v1.0

**VDE Specification v1.0** is frozen as of 2026-07-05.

Contents:

- Phase 0 (ADR-011)
- RFC-001 through RFC-005 (Accepted)
- Architecture Validation suite
- [SPECIFICATION.md](../../SPECIFICATION.md) manifest
- ADRs 001–012

Manifest path: [specification/SPECIFICATION.md](../../SPECIFICATION.md).

### 2. Architecture Freeze v1.0

| Layer | Status |
|-------|--------|
| Phase 0 | Frozen |
| RFC-001 Document Schema | Frozen |
| RFC-002 Layout Model | Frozen |
| RFC-003 Style Model | Frozen |
| RFC-004 Spatial Model | Frozen |
| RFC-005 Constraint Model | Frozen |
| Architecture Validation | Complete |

**Every architecture change after this point REQUIRES an ADR.** Not discussion. Not informal RFC edits to frozen semantics. An ADR that may bump Specification to v1.1.

RFC-006 and later RFCs **execute** the frozen architecture; they MUST NOT redefine IR-1–4 ownership (ADR-012).

### 3. IR numbering clarification

Canonical IR indices (amends ADR-012 §1):

| IR | Artifact | RFC / ADR |
|----|----------|-----------|
| IR-1 | LLT | RFC-002 |
| IR-2 | RSM | RFC-003 |
| IR-3 | RSMo | RFC-004 |
| IR-4 | RCM | RFC-005 |
| IR-5 | RGM | ADR-012 — Resolved Geometry Model |
| IR-6 | Render Model (RM) | RFC-006 (planned) |

Constraint resolution is an **implementation stage** between IR-4 and IR-5, not a separate IR.

### 4. Project identity

VDE is a **document compiler**. The first executable artifact is **`render_model.json`**, not a PDF. Renderers build backend trees from Render Model (ADR-015).

### 5. What comes next (not in v1.0)

Order of execution (see ADR-014):

1. RFC-006 Render Model — complete semantic pipeline (IR-6)
2. Reference Interpreter — JSON → IRs → `render_model.json`
3. Golden IR Conformance Suite — `spec-tests/`
4. Renderers — RM → backend render tree → output

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Continue architecture refinement | Validation complete; diminishing returns |
| RFC-006 then immediate PDF renderer | Skips executable spec and IR golden tests |
| Software version as spec version | Conflates implementation churn with semantic stability |
| Keep RGM as "IR-4.5" | Integer IR indices clearer for tooling and tests |

## Consequences

**Positive:** Clear stop line for architecture; spec/implementation separation; compiler debugging model.

**Negative:** RFC-006 must decide RGM schema normatively; Reference Interpreter is new work before any PDF.

**Neutral:** ADR-012 remains Accepted; IR numbering table superseded by this ADR.

## References

- [SPECIFICATION.md](../../SPECIFICATION.md)
- [Architecture Validation Report](../../architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md)
- [PIPELINE_SPECIFICATION.md](../../PIPELINE_SPECIFICATION.md)
- ADR-011, ADR-012
