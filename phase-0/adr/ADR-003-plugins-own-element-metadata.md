# ADR-003: Plugins Own Element Metadata

## Status

Accepted

## Context

MyOPIP hardcodes element behaviour across:

- Frontend: `inferIsSticky(typeId)`, element palette definitions
- Backend: `CANVAS_ELEMENT_TYPES`, `VISUAL_CANVAS_FLOW_BODY_TYPES`, `TRAILING_POSITION_TYPES`
- PDF: per-type flowable builders in `visual_element_flowables.py`

Adding a element type (e.g. `lab_result_table`) requires edits in multiple files and core knowledge of prescription domain.

## Decision

All element types are **plugins**. A plugin declares:

- Type id, display name, icon, category
- Property schema (for auto-generated inspector)
- Validators and defaults for **layout**, **style**, **behavior**
- Layout participation rules (flow, overlay, container)
- Renderer hooks (layout graph node → render tree nodes)
- Element-specific migration steps

The core engine:

- Loads plugins from a registry
- Validates that document elements reference registered plugins
- Invokes plugin hooks during normalization, layout, and render-tree generation

**No switch statements on element type in core.**

## Consequences

**Positive:**

- Third-party and domain-specific elements without forking VDE
- Property editors generated from schema (no hardcoded Vue controls for each type)
- MyOPIP prescription elements become `vde-plugin-*` packages

**Negative:**

- Plugin API must be designed carefully up front (RFC-007)
- Plugin versioning and compatibility matrix required

**Neutral:**

- First-party plugins ship in `plugins/` for text, image, table, line, rectangle

## Related

- [Glossary: Plugin](../03-glossary.md#plugin)
- [Terminology Mapping: Element types](../04-terminology-mapping.md#core-concepts)
- [Non-Goals: Hardcoded types](../08-non-goals.md#technical-exclusions)
- RFC-007 Plugin System (Phase 1)
