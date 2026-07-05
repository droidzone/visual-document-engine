# ADR-015: Render Model (IR-6) vs Backend Render Tree

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Supersedes** | Partial clarification of ADR-001, ADR-013 §3, ADR-014 |
| **Amends** | RFC-006 title and scope (number unchanged) |

## Context

The pipeline ends with IR-6 before any backend draws output. ADR-001 and prior docs called this artifact the **Render Tree**. That conflates two fundamentally different concepts:

1. **Render Model** — semantic, renderer-independent. Geometry, styles, content, clipping, transforms, opacity, paint ordering. Knows nothing about PDF, SVG, HTML, or Canvas.
2. **Backend Render Tree** — renderer-specific internal structure. ReportLab pages and canvas state, SVG `<g>`/`<path>`, Canvas `save()`/`fillText()`, etc.

Mixing these in RFC-006 would leak backend concerns into the specification and break the goal that ReportLab, HTML, SVG, Skia, Cairo, and WebGPU all consume the **same IR**.

This is the **final horizontal architecture expansion** before RFC-006 authoring. Further changes require implementation evidence and ADR.

## Decision

### 1. Rename IR-6: Render Model (RM)

| Was | Now |
|-----|-----|
| IR-6 Render Tree | **IR-6 Render Model (RM)** |
| `render_tree.json` | **`render_model.json`** |
| RFC-006 Render Tree | **RFC-006 Render Model** |
| Directory `RFC-006-render-tree/` | **`RFC-006-render-model/`** |

RFC number **006 is unchanged** ([RFC Index](../../rfcs/README.md)).

### 2. Revised compiler pipeline

```
Source Document
        │
        ▼
IR-1  Logical Layout Tree (LLT)       RFC-002
        │
        ▼
IR-2  Resolved Style Model (RSM)      RFC-003
        │
        ▼
IR-3  Resolved Spatial Model (RSMo)    RFC-004
        │
        ▼
IR-4  Resolved Constraint Model (RCM)  RFC-005
        │
        ▼
IR-5  Resolved Geometry Model (RGM)   ADR-012/013
        │
        ▼
IR-6  Render Model (RM)                RFC-006
        │
        ▼
Backend Render Tree                   (per renderer — NOT spec)
        │
        ▼
Renderer                              RFC-008
        │
        ▼
Output
```

Every **IR** remains platform-independent. **Backend render trees** are implementation details of each renderer.

### 3. RFC-006 mission

RFC-006 answers:

> **What information must exist before any renderer can draw the document?**

RFC-006 does **NOT** answer how ReportLab, SVG, or Canvas draws it.

### 4. Render Model node fields (normative direction)

Each render node in IR-6 MUST support (RFC-006 details schema):

| Field | Role |
|-------|------|
| `id` | Stable node identity |
| `geometry_ref` | Reference into RGM |
| `style_ref` | Reference into RSM |
| `content` | Resolved bound content |
| `clip` | Clip stack reference |
| `opacity` | Compositing opacity |
| `blend_mode` | Compositing mode |
| `visibility` | Render-time visibility |
| `paint_order` | Definitive draw sequence |
| `asset_refs` | Images, fonts, etc. |
| `metadata` | Traceability |
| `extensions` | Plugin/render hints |

RFC-006 MUST NOT define: PDF operators, SVG elements, Canvas API calls, ReportLab objects, HTML tags.

### 5. Render Capabilities

Introduce **Render Capabilities** (parallel to style capability levels in RFC-003):

Renderers declare supported capabilities. The Render Model schema stays constant.

| Capability | Level (example) |
|------------|-----------------|
| Opacity | Required |
| Blend mode | Optional |
| Shadow | Optional |
| Clip path | Required |
| Rotation | Optional |

Capability negotiation: renderer reads RM; unsupported features produce `RENDER_*` warnings or errors per renderer policy — not RM mutation.

### 6. Golden IR tests

Golden file renamed:

| Was | Now |
|-----|-----|
| `expected_render_tree.json` | **`expected_render_model.json`** |

Reference Interpreter output: `render_model.json`.

Backend render trees are **not** golden-tested at the specification level (optional per-renderer regression tests only).

### 7. Debugging protocol

When output is wrong:

1. Diff golden IRs through IR-6
2. **"Show me the Render Model"** — not the PDF, not the backend render tree

### 8. ADR-001 clarification

ADR-001's goal — shared immutable IR before device drawing — remains valid. **IR-6 is the Render Model.** The term **render tree** applies only to **backend-internal** structures built from RM by each renderer.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Keep "Render Tree" for IR-6 | Confuses spec IR with ReportLab/SVG internal trees |
| Separate RFC-016 for Render Model | RFC-006 slot reserved; rename scope only |
| Put geometry inside RM, skip RGM | ADR-012/013 already separate constraints from geometry |

## Consequences

**Positive:** Clean spec/implementation boundary; all backends share one IR; conformance testing stays semantic.

**Negative:** Documentation sweep required; ADR-001 terminology outdated in places.

**Neutral:** RFC-006 authoring begins with correct scope; no new IR indices.

## References

- [CONFORMANCE.md](../../CONFORMANCE.md)
- [SPECIFICATION.md](../../SPECIFICATION.md)
- ADR-001, ADR-013, ADR-014
- RFC-003 Style Capabilities (pattern for Render Capabilities)
