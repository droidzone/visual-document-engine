# Ownership Matrix

> **Validation 2** — Every concept has exactly one owner RFC.  
> **Status:** Complete (2026-07-05)

## Core concepts

| Concept | Owner RFC | Notes |
|---------|-----------|-------|
| Document schema | RFC-001 | Root persisted model |
| Page | RFC-001 | `pages[]` — size, margin, coordinate_space declaration |
| Container | RFC-001 | Identity, kind, parent refs |
| Element | RFC-001 | Identity, plugin_type, container membership |
| Group | RFC-001 | `groups[]` — selection/editing only |
| Master page | RFC-001 | `master_pages[]` |
| Asset reference | RFC-001 | `assets{}` |
| Variable declaration | RFC-001 | `variables{}` |
| Theme reference | RFC-001 | `theme_ref` |
| Binding declaration | RFC-001 | `binding` on elements |
| Behavior / interaction | RFC-001 | `behavior` — editor/runtime flags |
| Layout hierarchy | RFC-002 | **LLT** — logical tree output |
| Flow sequence | RFC-002 | `flow_sequence`, `layout_role` |
| Overlay participation | RFC-002 | Overlay layers in LLT |
| Layout role | RFC-002 | `layout_role` on nodes |
| Style declaration | RFC-001 | Author `style` on elements |
| Style resolution | RFC-003 | **RSM** — composed appearance |
| Style tokens | RFC-003 | Theme token resolution |
| Typography | RFC-003 | Font, size, line height |
| Color / fill / stroke | RFC-003 | Paint properties |
| Coordinate space | RFC-004 | **RSMo** `spaces[]` |
| Spatial region | RFC-004 | Logical regions, not numeric rects |
| Transform declaration | RFC-004 | Spatial transform chain |
| Clip declaration | RFC-004 | Clip regions in spatial model |
| Z-order / stacking context | RFC-004 | Stacking in RSMo |
| Constraint declaration | RFC-001 | `layout.constraints[]` on elements |
| Constraint vocabulary | RFC-005 | **RCM** — kinds, domains, priority |
| Constraint composition | RFC-005 | Merge rules across sources |
| Resolved geometry | ADR-012 → RFC-006/016 | **RGM** — numeric rects (proposed) |
| Render command | RFC-006 | Draw list nodes (planned) |
| Paint order | RFC-006 | Compositing sequence |
| Renderer backend | RFC-008 | PDF/HTML/SVG adapters |

## Explicit non-owners

| Concept | NOT owned by | Owned by |
|---------|--------------|----------|
| `x`, `y` numeric position | RFC-002, RFC-003, RFC-005 | RFC-001 (author intent) → RGM (resolved) |
| `font_size` resolved value | RFC-001, RFC-002 | RFC-003 (RSM) |
| `space_id` identity | RFC-001, RFC-002 | RFC-004 (RSMo) |
| `below` constraint kind | RFC-001, RFC-004 | RFC-005 (RCM) |
| Page break result | RFC-002 | RFC-010 (pagination) |
| Bound text content | RFC-001 binding expr | RFC-009 → Render Tree |

## Duplicate check

| Potential overlap | Resolution |
|-------------------|------------|
| Page margin in Document vs spatial | RFC-001 declares; RFC-004 may reference as region; RGM resolves numeric inset |
| `z_index` in Document vs RSMo | RFC-001 author value; RFC-004 owns stacking semantics in RSMo |
| Element `layout.position` vs constraint | RFC-001 stores author intent; RFC-005 expresses relationships; solver → RGM |
| Style on container | RFC-001 allows; RFC-003 resolves if present; LLT may reference container nodes |

**Result:** No unresolved duplicate ownership. All overlaps have explicit handoff rules.

## Phase 0 / cross-cutting

| Concept | Owner |
|---------|-------|
| Error categories | Phase 0 §15 Error Model |
| Determinism | ADR-001, ADR-012 |
| Immutability | ADR-001 |
| Plugin registry | RFC-007 (planned) |
| IR naming | ADR-012 |
