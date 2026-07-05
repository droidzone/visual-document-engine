# ADR-010: Validation Before Rendering

## Status

Accepted

## Context

Failing late in ReportLab (or any renderer) produces opaque errors and partial PDFs. Invalid documents should fail fast with structured diagnostics.

## Decision

1. **Validation** MUST run before migration/normalization in the public pipeline entry (validation may repeat after migration if schema changes).
2. No stage after validation MAY pass `error`-severity issues to the next stage silently.
3. **Renderers MUST NOT** be invoked when upstream stages report `error` severity ([Error Model](../15-error-model.md)).
4. Validation MUST NOT mutate the document ([Engine Invariants](../10-engine-invariants.md)).

Warnings MAY proceed; errors MUST abort.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Best-effort render | Produces misleading partial output |
| Validate only in editor | Server-side render must be equally strict |

## Consequences

**Positive:** Predictable failures; AI/humans get validation report with `suggested_fix`.

**Negative:** Stricter inputs; legacy MyOPIP JSON may need migration before first valid render.

## References

- [Error Model](../15-error-model.md)
- [ADR-006 Layered pipeline](./ADR-006-layered-pipeline.md)
- RFC-001 Document Schema
