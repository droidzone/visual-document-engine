# Performance Philosophy

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — benchmarks come later; philosophy applies from day one

This document defines **how** VDE thinks about performance. It does not set numeric targets (those belong in RFCs and ADRs as the engine matures). It MUST be read alongside [Engineering Principles](./00-engineering-principles.md): **correctness before performance**.

---

## Core beliefs

### Layout SHOULD be O(n) where practical

Algorithms that traverse elements, constraints, or render-tree nodes SHOULD be linear in the number of nodes. Hidden quadratic behaviour (nested scans per element, all-pairs constraint checks) SHOULD NOT ship without ADR justification.

### Avoid hidden quadratic algorithms

Contributors MUST watch for:

- Repeated full-document walks inside per-element handlers
- Constraint resolution that re-scans all elements for each constraint
- Naive nested group/container expansion without indexing

Phase 1 RFCs (Geometry, Constraints, Layout) MUST call out expected complexity class.

### Cache immutable intermediate representations

Once produced, immutable objects (**normalized document**, **layout graph**, **render tree**) MAY be cached keyed by:

- Document hash + schema version
- Binding data hash
- Theme hash

Caches MUST invalidate on any input change. Cached objects MUST NOT be mutated.

### Prefer incremental recomputation over full relayout

Editor interactions (move one element, edit one binding) SHOULD trigger incremental updates where RFCs define dirty regions. Full pipeline re-runs are acceptable in Phase 4; incremental layout is a SHOULD for Phase 6+ editor responsiveness.

### Renderers SHOULD stream when possible

Large documents SHOULD support page-at-a-time rendering without holding entire output in memory where the output format allows.

### Measure before optimizing

Performance regressions SHOULD be caught in CI once benchmarks exist (Phase 5+). Premature micro-optimization MUST NOT violate layer boundaries or immutability.

---

## Non-goals (performance)

- Real-time 60fps canvas for thousand-element documents (Phase 6 editor MAY degrade gracefully)
- Sub-millisecond layout for trivial documents (reasonable latency is acceptable)
- Beating hand-tuned ReportLab scripts on day one (parity and correctness first)

---

## Future work

| Topic | Where defined |
|-------|---------------|
| Layout cache invalidation rules | RFC-002, RFC-004 |
| Render-tree memoization | RFC-006 |
| Golden test performance budget | ADR-008 (proposed) |
| Headless render worker scaling | Phase 7 adapters |

---

## Related

- [Engineering Principles — Correctness before performance](./00-engineering-principles.md#correctness-before-performance)
- [Engine Invariants](./10-engine-invariants.md)
- [Non-Goals](./08-non-goals.md)
