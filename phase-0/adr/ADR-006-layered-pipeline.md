# ADR-006: Layered Pipeline Architecture

## Status

Accepted

## Context

Document processing could be organized as a monolithic "render function" (as in early MyOPIP `assemble_visual_canvas_prescription`) or as explicit layers with single responsibilities.

Monolithic approaches mix validation, layout, and ReportLab drawing, making testing and alternative renderers impractical.

## Decision

VDE MUST implement a fixed layered pipeline:

```
Document → Validation → Migration → Normalization → Binding
  → Constraint Solver → Geometry → Layout → Render Tree → Renderer
```

Each layer:

- Has one responsibility ([Design Philosophy](../02-design-philosophy.md))
- Consumes immutable input from the previous stage
- Produces immutable output for the next
- MUST be independently unit-testable

Adapters invoke the pipeline; they do not replace internal layers.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Monolithic render() | Untestable; ReportLab-coupled |
| Optional layers (skip validation in dev) | Violates [ADR-010](./ADR-010-validation-before-rendering.md) |
| Renderer-driven layout (HTML-first) | Breaks determinism for print |

## Consequences

**Positive:** Clear RFC boundaries (001–006 map to layers); parallel team ownership possible.

**Negative:** More boilerplate between layers; requires defined IRs (layout graph, render tree).

## References

- [System Architecture Overview](../05-system-architecture-overview.md)
- [Engine Invariants](../10-engine-invariants.md)
- [ADR-001](./ADR-001-render-tree-intermediate-representation.md)
- [ADR-002](./ADR-002-separate-layout-and-rendering.md)
