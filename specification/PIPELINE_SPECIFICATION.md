# VDE Pipeline Specification

> **Status:** Architecture Validation v1.0 (2026-07-05)  
> **Gate:** Complete [Architecture Validation](./architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md) before RFC-006  
> **Audience:** First document after [Phase 0](./phase-0/README.md) for new contributors

This is the **canonical overview** of the Visual Document Engine compiler pipeline. It describes stages, ownership, inputs, outputs, invariants, extension points, and validation checkpoints — not implementation.

---

## Executive summary

VDE is a **document compiler**. A versioned document (RFC-001) passes through immutable IRs until a **Render Model (RM, IR-6)** is produced. Renderers build backend-specific render trees from RM — those trees are **not** part of the specification ([ADR-015](./phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)).

```
Stage 1   Document          RFC-001
Stage 2   LLT               RFC-002   IR-1
Stage 3   RSM               RFC-003   IR-2
Stage 4   RSMo              RFC-004   IR-3
Stage 5   RCM               RFC-005   IR-4
          ─── Constraint Resolution (implementation) ───
Stage 6   RGM               ADR-012/013  IR-5
Stage 7   Render Model      RFC-006   IR-6 (RM)
Stage 8   Backend Render Tree         (per renderer — NOT spec)
Stage 9   Renderer          RFC-008
```

**Frozen architecture:** Phase 0 + RFC-001–005 ([ADR-012](./phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)). Changes via ADR only.

---

## Stage reference

### Stage 1 — Document

| Field | Value |
|-------|-------|
| **Purpose** | Canonical persisted model — what the author/editor saved |
| **Owner RFC** | [RFC-001](./rfcs/RFC-001-document-schema/) |
| **Input** | Editor writes, migration, adapter import |
| **Output** | Normalized document (same schema, defaults applied) |
| **Invariants** | No runtime binding values; no renderer commands; stable IDs |
| **Extension points** | `extensions`, `metadata.custom`, plugin fields |
| **Validation** | RFC-001 VAL-* rules; abort before pipeline on error |

**Adds:** Object identity, schema structure, declarative layout/style/behavior/binding sections.

**Never modifies:** N/A (source artifact).

---

### Stage 2 — Logical Layout Tree (LLT)

| Field | Value |
|-------|-------|
| **Purpose** | Logical layout hierarchy — container kinds, flow order, overlay participation |
| **Owner RFC** | [RFC-002](./rfcs/RFC-002-layout-model/) |
| **Input** | Normalized document |
| **Output** | **LLT** (IR-1) |
| **Invariants** | LLAY-1–10; no coordinates; deterministic |
| **Extension points** | Reserved node kinds (`symbol_instance`, `master_page_reference`) |
| **Validation** | `LAYOUT_*` errors |

**Consumes:** Document containers, elements, `flow_sequence`, `layout_participation`  
**Produces:** Tree of layout nodes with `layout_role`  
**Never modifies:** Document

**Adds:** Logical hierarchy, flow sequence, overlay layers, child ordering.

---

### Stage 3 — Resolved Style Model (RSM)

| Field | Value |
|-------|-------|
| **Purpose** | Resolved appearance per object — typography, color, borders, tokens |
| **Owner RFC** | [RFC-003](./rfcs/RFC-003-style-model/) |
| **Input** | Normalized document + theme token provider |
| **Output** | **RSM** (IR-2) — map keyed by `source_id` |
| **Invariants** | STY-1–10; no geometry; immutable |
| **Extension points** | `style.extensions`, style catalog, style tokens |
| **Validation** | `STYLE_*` errors |

**Consumes:** Document `style`, `theme_ref`, plugin defaults  
**Produces:** `resolved_style` per element (optional container/page entries)  
**Never modifies:** Document, LLT

**Adds:** Composed style, style origin trace, capability hints.

**Parallel with:** LLT construction (no dependency between IR-1 and IR-2).

---

### Stage 4 — Resolved Spatial Model (RSMo)

| Field | Value |
|-------|-------|
| **Purpose** | Spatial annotation — coordinate spaces, regions, transforms, clips, stacking |
| **Owner RFC** | [RFC-004](./rfcs/RFC-004-spatial-model/) |
| **Input** | LLT + RSM (hints for padding, overflow, clip) |
| **Output** | **RSMo** (IR-3) |
| **Invariants** | SPAT-1–10; no numeric geometry in v1.0 interchange |
| **Extension points** | Spatial tokens; reserved 3D/perspective |
| **Validation** | `SPACE_*` errors |

**Consumes:** LLT, RSM (read-only)  
**Produces:** `spaces[]`, spatial node bindings, transform/clip declarations  
**Never modifies:** Document, LLT, RSM

**Adds:** `space_id` identities, inherited spatial context, logical regions.

---

### Stage 5 — Resolved Constraint Model (RCM)

| Field | Value |
|-------|-------|
| **Purpose** | Declarative spatial relationships — vocabulary, domains, priority |
| **Owner RFC** | [RFC-005](./rfcs/RFC-005-constraint-model/) |
| **Input** | LLT + RSM + RSMo + document `layout.constraints[]` |
| **Output** | **RCM** (IR-4) |
| **Invariants** | CON-1–10; no solved geometry; immutable |
| **Extension points** | Plugin constraint types (RFC-007); constraint tokens |
| **Validation** | `CONSTR_*` errors |

**Consumes:** IR-1, IR-2, IR-3, document constraint declarations  
**Produces:** Composed constraint set with domains and lifecycle  
**Never modifies:** Document, LLT, RSM, RSMo

**Adds:** Relationship semantics (`below`, `equal_width`, `inside`, …).

---

### Stage 5.5 — Resolved Geometry Model (RGM)

| Field | Value |
|-------|-------|
| **Purpose** | Numeric renderer-independent geometry — rects, clips, resolved transforms |
| **Owner** | ADR-012, ADR-013 — IR-5 |
| **Input** | IR-1–4 + constraint resolution (implementation) |
| **Output** | **RGM** — bounding boxes, clip paths, transform matrices |
| **Invariants** | TBD normative in RFC-006 or ADR-015 |
| **Validation** | Geometry errors (category `geometry`) |

**Why separate from RCM:** Constraints are relationships; geometry is positions. Renderers consume geometry, not constraints.

---

### Stage 7 — Render Model (RM)

| Field | Value |
|-------|-------|
| **Purpose** | Semantic draw information — what to draw, in what order, before any backend |
| **Owner RFC** | RFC-006 (not started) |
| **Input** | LLT + RSM + RSMo + RCM + RGM (+ bound content from RFC-009) |
| **Output** | **Render Model** (IR-6) — `render_model.json` |
| **Invariants** | ADR-001, ADR-015; immutable; no layout algorithms; no backend commands |
| **Extension points** | Render Capabilities (ADR-015); plugin metadata on nodes |
| **Validation** | `RM_*` errors |

**Expected composition:**

```
Render Model = compose(LLT, RSM, RSMo, RCM, RGM, bound_content)
```

**Each render node:** id, geometry_ref, style_ref, content, clip, opacity, blend_mode, visibility, paint_order, asset_refs, metadata, extensions.

**Must NOT contain:** PDF operators, SVG elements, Canvas API, ReportLab objects, HTML tags.

**Adds:** Paint order, clip references, resolved content, compositing semantics.

---

### Stage 8 — Backend Render Tree (NOT spec)

| Field | Value |
|-------|-------|
| **Purpose** | Renderer-internal structure built from Render Model |
| **Owner** | Each renderer implementation |
| **Examples** | ReportLab page/canvas stack; SVG `<g>`/`<path>`; Canvas `save()`/`fillText()` |

Not golden-tested at specification level.

---

### Stage 9 — Renderer

| Field | Value |
|-------|-------|
| **Purpose** | Device output — PDF, HTML DOM, SVG, Canvas |
| **Owner RFC** | [RFC-008](./rfcs/) (planned) |
| **Input** | Render Model (IR-6) only |
| **Output** | Device bytes / DOM |
| **Never computes** | Layout, constraints, style merging |

---

## Cross-cutting concerns

| Concern | Owner | Stage |
|---------|-------|-------|
| Data binding | RFC-009 | Before/at Render Model |
| Pagination | RFC-010 | After geometry; may split pages |
| Plugins | RFC-007 | Extension metadata all stages |
| Assets / fonts | RFC-011, RFC-012 | Resolution at render prep |
| Security | RFC-014 | All stages |
| Errors | [Error Model](./phase-0/15-error-model.md) | Accumulated; never silently dropped |

---

## Diagrams

- [Information flow](./architecture-validation/diagrams/information-flow.md) — annotated pipeline
- [Architecture Consistency Review](./ARCHITECTURE_CONSISTENCY_REVIEW.md)
- Per-RFC diagrams in `rfcs/RFC-00*/diagrams/`

---

## Validation artifacts

Before RFC-006, complete:

| Artifact | Path |
|----------|------|
| Architecture Validation Report | [architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md](./architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md) |
| Ownership Matrix | [architecture-validation/OWNERSHIP_MATRIX.md](./architecture-validation/OWNERSHIP_MATRIX.md) |
| Transformation Matrix | [architecture-validation/TRANSFORMATION_MATRIX.md](./architecture-validation/TRANSFORMATION_MATRIX.md) |
| Traceability Matrix | [architecture-validation/TRACEABILITY_MATRIX.md](./architecture-validation/TRACEABILITY_MATRIX.md) |
| Data flow walkthrough | [architecture-validation/DATA_FLOW_WALKTHROUGH.md](./architecture-validation/DATA_FLOW_WALKTHROUGH.md) |

After RFC-006:

| Artifact | Path |
|----------|------|
| Reference Interpreter | [implementations/reference-interpreter/README.md](./implementations/reference-interpreter/README.md) |
| Golden IR Conformance Suite | [spec-tests/README.md](./spec-tests/README.md) |

---

## Related

- [Phase 0 Foundation](./phase-0/README.md)
- [RFC Index](./rfcs/README.md)
- [IMPLEMENTATION_ROADMAP.md](../docs/IMPLEMENTATION_ROADMAP.md)
- [ADR-012 IR Pipeline Freeze](./phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)
