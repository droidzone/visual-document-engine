# ADR-002: Separate Layout and Rendering

## Status

Accepted

## Context

The MyOPIP visual builder interleaves layout decisions with ReportLab flowable construction (`visual_canvas_assembly.py` builds `KeepTogether`, frames, and positioned overlays while computing buckets). This made WYSIWYG work but prevents:

- Alternative renderers
- Unit testing layout without ReportLab
- Reusing layout for HTML preview structurally identical to PDF

## Decision

**Layout** and **rendering** are strictly separate concerns:

| Concern | Owner | Output |
|---------|-------|--------|
| Constraints, geometry, pagination, flow | Layout engine + geometry engine | **Layout graph** |
| Draw order, clips, transforms | Render tree generator | **Render tree** |
| Device bytes | Renderer | PDF/HTML/SVG/… |

Business logic (what text to show, clinical formatting) resolves in **binding** and **plugins**, not in renderers.

## Consequences

**Positive:**

- Layout tests run without ReportLab installed
- ReportLab-specific hacks (flowables, frames) isolated to `vde-render-reportlab`
- Clear contributor mental model

**Negative:**

- Initial refactor cost when migrating MyOPIP pipeline
- Some ReportLab features (e.g. paragraph wrapping) need explicit layout support upfront

**Neutral:**

- Phase 3 ASCII renderer can validate layout without any binary renderer

## Related

- [Design Philosophy: Renderer independent](../02-design-philosophy.md#3-renderer-independent-layout)
- [Terminology Mapping: Pipeline files](../04-terminology-mapping.md#pipeline-and-files)
- [ADR-001: Render tree](./ADR-001-render-tree-intermediate-representation.md)
- RFC-004 Geometry, RFC-008 Renderer API (Phase 1)
