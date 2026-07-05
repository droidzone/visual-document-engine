# ADR-001: Render Tree as Intermediate Representation

## Status

Accepted — **terminology clarified by [ADR-015](../../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)** (2026-07-05)

## Context

VDE must support multiple output targets (PDF, HTML, SVG, Canvas, React PDF) from the same document. Two approaches were considered:

1. **Direct rendering:** Each renderer reads the **layout graph** (or worse, raw document JSON) and interprets it independently.
2. **Shared intermediate representation:** A single immutable **Render Model (IR-6)** is generated once; each renderer builds its own backend render tree from it.

Direct rendering duplicates transform logic (clips, opacity, rotation, nesting) across renderers and causes visual drift between outputs.

## Decision

Introduce an immutable **Render Model (RM)** as IR-6 — the final **specification-level** IR before any device-specific drawing:

```
Document → … → IR-1 … IR-5 → Render Model (IR-6) → Backend Render Tree → Renderer → Output
```

- **IR-1 through IR-5** hold layout, style, space, constraints, and geometry (RFC-002–006, ADR-012).
- **Render Model (IR-6)** holds semantic draw information: geometry refs, style refs, content, clip, opacity, paint order — **no PDF/SVG/HTML commands**.
- **Backend render tree** is renderer-internal (ReportLab canvas stack, SVG DOM, Canvas API) — **not** part of the VDE specification.
- **Renderers** consume Render Model only; they implement RM → backend tree → device operations.

Renderers must **not** read document JSON. The compiler must **not** emit PDF or HTML.

> **Note (ADR-015):** This ADR originally used "render tree" for IR-6. That term now applies only to backend-internal structures. IR-6 is the **Render Model**.

## Consequences

**Positive:**

- Cross-renderer consistency tests compare the same **Render Model** input
- New renderers are additive; build backend tree from RM only
- Visual diff tools can operate on Render Model independent of backend

**Negative:**

- Extra allocation step (IR-5 → Render Model; RM → backend render tree)
- Render Model schema must be versioned and stable (RFC-006)

**Neutral:**

- Some renderer-specific features (PDF annotations) may require optional RM extensions via **Render Capabilities** (ADR-015)

## Related

- [Glossary: Render Model](../03-glossary.md) — IR-6
- [ADR-015: Render Model vs Backend Render Tree](../../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)
- [ADR-002: Separate layout and rendering](./ADR-002-separate-layout-and-rendering.md)
- RFC-006 Render Model (Phase 1)
