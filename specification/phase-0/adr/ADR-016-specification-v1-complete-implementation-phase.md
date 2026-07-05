# ADR-016: VDE Specification v1.0 Complete — Implementation Phase Entry

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Supersedes** | Partial update to ADR-013, ADR-014 implementation order |

## Context

RFC-001 through RFC-006 are **Accepted**. Architecture Validation is complete. ADR-015 clarified Render Model vs backend render trees. The specification is **complete enough to build** — not complete forever, but further architecture work has diminishing returns compared to implementation feedback.

The project transitions from **architecture design** to **engineering execution**.

## Decision

### 1. Declare VDE Specification v1.0 COMPLETE

**VDE Specification v1.0** is complete as of 2026-07-05.

Contains: Phase 0, RFC-001–006, Architecture Validation, Pipeline Specification, Conformance model, ADRs 001–016.

Manifest: [SPECIFICATION.md](../../SPECIFICATION.md) — status **Complete**.

Amendments to frozen semantics require **ADR** → Specification v1.1.

### 2. Change contributor role: architect → compiler engineer

All contributors (human and AI) MUST operate as **compiler engineers**:

> **The specification is normative. Faithfully implement it. If the specification appears incomplete or contradictory, stop and propose an ADR. Do not invent architecture.**

See [COMPILER_ENGINEER.md](../../../docs/COMPILER_ENGINEER.md).

### 3. Implementation order (revised)

| Step | Project | Purpose |
|------|---------|---------|
| 1 | **implementations/spec-validator** | Document → schema + RFC validation → normalized JSON. **No IRs.** |
| 2 | **implementations/reference-interpreter** | Pure stage functions: Document → LLT → … → RM |
| 3 | **IR Inspector** (`vde inspect`) | DevTools for every IR stage |
| 4 | **IR Diff** (`vde diff`) | Compare IR artifacts |
| 5 | **conformance** | Golden IR suite — CI gate before renderers |
| 6 | ReportLab renderer | Dumb RM consumer |
| 7 | HTML, SVG renderers | Same RM input |
| 8 | Vue editor, adapters | Mutate Document only |

**Validator BEFORE interpreter.** Every stage assumes valid normalized input.

### 4. Reference interpreter properties

Each pipeline stage MUST be:

- A **pure function**: `Input → Output`
- **Independently executable** via CLI (`vde build-llt`, `vde build-rsm`, …)
- **Free of global mutable state**
- **Deterministic**

### 5. Golden IR tests as primary CI gate

Conformance CI compares generated IRs to golden files **byte-for-byte** (canonical JSON policy per future ADR). PDF comparison is secondary renderer regression only.

### 6. Renderer design check

If a renderer must "figure things out," the gap belongs in the specification or interpreter — not the renderer. ReportLab renderer target: `for node in render_model: draw(node)`.

### 7. Stop writing RFCs temporarily

No new semantic RFCs until implementation proves a limitation. RFC-007+ resume via ADR-gated need.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Reference interpreter first | Invalid documents complicate every stage |
| Continue architecture RFCs | Diminishing returns; RFC-006 completes semantic pipeline |
| PDF golden tests as CI gate | Hides IR bugs; renderer-coupled |

## Consequences

**Positive:** Clear execution order; validator as single entry point; IR tooling for debugging.

**Negative:** Validator project adds step before visible pipeline output.

**Neutral:** `spec-tests/` migrates to `conformance/` layout.

## References

- [SPECIFICATION.md](../../SPECIFICATION.md)
- [COMPILER_ENGINEER.md](../../../docs/COMPILER_ENGINEER.md)
- [IMPLEMENTATION_ROADMAP.md](../../../docs/IMPLEMENTATION_ROADMAP.md)
- ADR-013, ADR-014, ADR-015
