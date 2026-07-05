# Architectural Decision Record (ADR) Index

> **Numbers are reserved and fixed.** New decisions use ADR-017+.

ADRs capture **why** key decisions were made. RFCs capture **what** to build.

Lifecycle: [Specification Lifecycle](./13-specification-lifecycle.md)  
Template: [ADR-TEMPLATE.md](./ADR-TEMPLATE.md)

---

## Status legend

| Status | Meaning |
|--------|---------|
| **Accepted** | Decision is in effect |
| **Proposed** | Under discussion |
| **Deprecated** | No longer recommended |
| **Superseded** | Replaced by another ADR |

---

## Reserved ADRs (001–016)

| ADR | Title | Status | Summary |
|-----|-------|--------|---------|
| [ADR-001](./adr/ADR-001-render-tree-intermediate-representation.md) | Shared IR before rendering | Accepted | Render Model (IR-6); backend render tree per renderer (ADR-015) |
| [ADR-002](./adr/ADR-002-separate-layout-and-rendering.md) | Layout vs Rendering | Accepted | Layout and drawing strictly isolated |
| [ADR-003](./adr/ADR-003-plugins-own-element-metadata.md) | Plugin Metadata | Accepted | Element types, defaults, validators live in plugins |
| [ADR-004](./adr/ADR-004-immutable-document-transformations.md) | Immutable Transformations | Accepted | Pipeline never mutates input documents |
| [ADR-005](./adr/ADR-005-framework-independence.md) | Framework Independence | Accepted | Core has zero Django/Vue/ReportLab deps |
| [ADR-006](./adr/ADR-006-layered-pipeline.md) | Layered Pipeline | Accepted | Fixed multi-stage pipeline with single-responsibility layers |
| [ADR-007](./adr/ADR-007-deterministic-rendering.md) | Deterministic Rendering | Accepted | Same inputs → same outputs; golden tests pin variables |
| [ADR-008](./adr/ADR-008-performance-philosophy.md) | Performance Philosophy | Accepted | Correctness first; O(n) layout; defers numeric SLOs |
| [ADR-009](./adr/ADR-009-versioned-schema.md) | Versioned Schema | Accepted | Every document has schema_version + migrations |
| [ADR-010](./adr/ADR-010-validation-before-rendering.md) | Validation Before Rendering | Accepted | Errors abort before renderer; no partial PDFs |
| [ADR-011](./adr/ADR-011-phase-0-foundation-freeze.md) | Phase 0 v1.0 Freeze | Accepted | Phase 0 frozen; RFC-001 begins; no core code until RFC-001–006 Accepted |
| [ADR-012](./adr/ADR-012-intermediate-representation-pipeline-freeze.md) | IR Pipeline Freeze | Accepted | IR-1–4 frozen; RFC-001–005 Accepted; RGM proposed; architecture changes via ADR only |
| [ADR-013](./adr/ADR-013-specification-v1-architecture-freeze.md) | Specification v1.0 Freeze | Accepted | VDE Spec v1.0 manifest; IR-5 RGM, IR-6 Render Model; architecture freeze complete |
| [ADR-014](./adr/ADR-014-reference-interpreter-and-golden-ir-tests.md) | Reference Interpreter | Accepted | Executable spec; golden IR tests primary; renderers after IR-6 |
| [ADR-015](./adr/ADR-015-render-model-vs-backend-render-tree.md) | Render Model vs Backend Tree | Accepted | IR-6 = Render Model; backend render trees not spec; Render Capabilities |
| [ADR-016](./adr/ADR-016-specification-v1-complete-implementation-phase.md) | Spec v1.0 Complete | Accepted | Implementation phase; validator before interpreter; compiler engineer role |

---

## Future ADRs (017+)

| ADR | Topic | Status |
|-----|-------|--------|
| [ADR-017](./adr/ADR-017-overlay-metadata-resolution-policy.md) | Overlay metadata resolution (Stage 2 LLT) | Accepted |

Suggested topics for ADR-018+:

| Proposed | Topic |
|----------|-------|
| ADR-018 | Canonical JSON policy for golden IR tests |
| ADR-019 | Coordinate space normalization (editor top-left vs PDF bottom-left) |
| ADR-020 | Golden PDF tolerance policy (secondary renderer tests) |
| ADR-021 | Command history vs CRDT for collaboration |

---

## When to add an ADR

Add ADR-017+ when:

- Choosing between architectural alternatives with long-term cost
- Amending Phase 0 v1.0 vocabulary or invariants
- Deprecating public API patterns
- Documenting exceptions to [Engineering Principles](./00-engineering-principles.md)

Do **not** add ADRs for routine RFC-covered implementation details.

---

## Related

- [RFC Index](../rfcs/README.md)
- [Specification Lifecycle](./13-specification-lifecycle.md)
