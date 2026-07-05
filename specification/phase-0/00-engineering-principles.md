# Engineering Principles

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval (see [Vocabulary Freeze](./03-glossary.md#vocabulary-freeze))

These are **immutable engineering rules**. They are not the project vision ([01-project-vision.md](./01-project-vision.md)) and not layer-specific design ([02-design-philosophy.md](./02-design-philosophy.md)). When two RFCs disagree, **these principles win**.

---

## Normative language

All VDE specifications (Phase 0, RFCs, ADRs) use RFC 2119 terminology:

| Term | Meaning |
|------|---------|
| **MUST** | Absolute requirement |
| **MUST NOT** | Absolute prohibition |
| **SHOULD** | Recommended; deviation requires documented justification in an ADR |
| **SHOULD NOT** | Not recommended; strong preference against |
| **MAY** | Optional |

Example: "The **Render Tree MUST** be immutable." is normative. "The Render Tree should be immutable." is informal and MUST NOT appear in Accepted RFCs.

---

## Principles

### Correctness before performance

The engine MUST produce correct layout and output before optimizing for speed. Performance improvements MUST NOT change observable results without an ADR and updated golden tests.

### Determinism before convenience

The same inputs MUST yield the same outputs. Convenience APIs that introduce non-determinism (implicit mutation, unordered iteration affecting layout) MUST NOT ship in core.

### Architecture before implementation

Layer boundaries, public APIs, and intermediate representations MUST be defined in Accepted RFCs before implementation merges. Code without spec is provisional only.

### Specification before code

RFCs and ADRs precede merged implementation. Exceptions: Phase 3 prototypes explicitly scoped as non-production.

### Interfaces before implementations

Public APIs and plugin/renderer contracts MUST be defined before internal implementations. Host applications depend on interfaces, not internals.

### Composition over inheritance

Subsystems MUST compose via registries, pipelines, and plugins. Deep inheritance hierarchies for elements or renderers MUST NOT be used.

### Data driven before switch statements

Element behaviour, property schemas, and layout rules MUST be declared in plugin metadata. Core code MUST NOT branch on hardcoded element type strings.

### Everything versioned

Documents, schemas, public APIs, and plugins MUST declare compatible version ranges. Undocumented version changes MUST NOT ship.

### Everything testable

Every layer MUST be unit-testable in isolation. Untested public API MUST NOT merge.

### Everything documented

Accepted behaviour MUST appear in RFCs or Phase 0. Undocumented behaviour is a bug.

---

## Conflict resolution

When documents conflict, resolve in this order:

1. [Engine Invariants](./10-engine-invariants.md)
2. This document (Engineering Principles)
3. [Design Philosophy](./02-design-philosophy.md)
4. Accepted ADRs
5. Accepted RFCs
6. Draft RFCs

If conflict persists, stop implementation and file an ADR.

---

## Related

- [Glossary — Vocabulary Freeze](./03-glossary.md#vocabulary-freeze)
- [Engine Invariants](./10-engine-invariants.md)
- [Performance Philosophy](./11-performance-philosophy.md)
- [Contributing Guide — Guidelines for AI Contributors](./07-contributing-guide.md#guidelines-for-ai-contributors)
