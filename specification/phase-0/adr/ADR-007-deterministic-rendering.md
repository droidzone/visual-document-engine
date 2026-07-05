# ADR-007: Deterministic Rendering

## Status

Accepted

## Context

Print and legal documents require that the same inputs produce identical output. Convenient shortcuts (unordered dict iteration affecting layout, system fonts without embedding, timestamps in default bindings) introduce drift.

## Decision

1. VDE core pipeline MUST be deterministic for fixed inputs: document JSON, theme, binding data, renderer config, and schema version.
2. Non-deterministic inputs (current date, random IDs) MUST be injectable via binding context for tests.
3. Layout algorithms MUST NOT depend on hash iteration order or parallel race results.
4. Golden tests MUST pin all non-deterministic binding inputs.

Renderer-specific variance (font subsetting, float rounding) MUST be documented with tolerance policy in Phase 5 RFCs/ADRs — not silently ignored.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Best-effort WYSIWYG | Unacceptable for prescriptions, invoices, legal docs |
| Determinism only in CI | Hides production bugs |

## Consequences

**Positive:** Golden PDF/HTML tests meaningful; AI can reproduce bugs reliably.

**Negative:** Stricter binding and font handling required early (RFC-012).

## References

- [Engineering Principles — Determinism before convenience](../00-engineering-principles.md#determinism-before-convenience)
- [ADR-009](./ADR-009-versioned-schema.md)
