# ADR-008: Performance Philosophy Adoption

## Status

Accepted

## Context

Performance work often begins with premature micro-optimization or, conversely, is deferred until unfixable quadratic algorithms ship. VDE needs guiding principles before benchmarks exist.

## Decision

Adopt [Performance Philosophy](../11-performance-philosophy.md) as binding project policy:

1. **Correctness before performance** — optimizations MUST NOT change observable output.
2. Layout SHOULD be O(n) where practical; quadratic algorithms require ADR justification.
3. Immutable intermediate representations MAY be cached with correct invalidation.
4. Incremental relayout is a SHOULD for editor responsiveness (post core layout).
5. Numeric SLOs deferred until Phase 5 baselines; philosophy applies from Phase 4.

RFC-004, RFC-005, RFC-006 MUST state expected complexity class for core algorithms.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Benchmarks-first | Blocks architecture before implementations exist |
| No performance guidance | Risk of unfixable layout hot paths |

## Consequences

**Positive:** RFC reviewers can reject hidden O(n²) designs early.

**Negative:** Some convenient naive implementations rejected.

## References

- [11-performance-philosophy.md](../11-performance-philosophy.md)
- [Engineering Principles — Correctness before performance](../00-engineering-principles.md#correctness-before-performance)
