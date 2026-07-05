# RFC-006: Render Model

| Field | Value |
|-------|-------|
| **Status** | **Accepted** |
| **Author(s)** | VDE Architecture |
| **Created** | 2026-07-05 |
| **Updated** | 2026-07-05 |
| **Supersedes** | Reserved title *Render Tree* (renamed per [ADR-015](../../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)) |
| **Superseded by** | — |
| **Phase 0 version** | 1.0 |
| **Spec version** | 1.0.0 |
| **Depends on** | [RFC-001](../RFC-001-document-schema/) (Accepted), [RFC-002](../RFC-002-layout-model/) (Accepted), [RFC-003](../RFC-003-style-model/) (Accepted), [RFC-004](../RFC-004-spatial-model/) (Accepted), [RFC-005](../RFC-005-constraint-model/) (Accepted) |

> **Design specification only.** No production code, pseudocode, public APIs, font shaping, image decoding, or backend drawing commands.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [Glossary](../../phase-0/03-glossary.md) and prior RFCs — not redefined here.

---

## Abstract

RFC-006 defines the **Render Model (RM)** — IR-6, the final **renderer-independent** intermediate representation of a fully resolved VDE document. It specifies what information MUST exist before any backend (ReportLab, HTML, SVG, Canvas, Skia, Cairo, WebGPU) can paint output.

The Render Model composes LLT, RSM, RSMo, RCM, RGM, and bound content into an immutable, deterministic snapshot. It defines render node structure, paint semantics, text/image/vector logical models, render ordering, clipping references, asset references, validation rules, render invariants, and the **Render Capability** model.

RFC-006 does **not** define painting, PDF operators, SVG elements, HTML tags, or Canvas API calls. Backend **render trees** are renderer-internal ([ADR-015](../../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)).

This is the **last major semantic RFC** before executable specification (Reference Interpreter + golden IR tests).

---

## Motivation

RFC-001 through RFC-005 define document structure, layout, appearance, space, and constraints. Constraint resolution and geometry produce numeric bounds (RGM). Binding evaluation produces resolved content. Something must unify these into one renderer-neutral draw snapshot.

Without RFC-006:

- Each renderer would merge IRs differently
- Debugging would require PDFs instead of canonical JSON
- Cross-language conformance would be impossible

RFC-006 answers:

> **What information must exist before any renderer can paint the document?**

---

## Goals

- Define **Render Model (RM)** as IR-6 — immutable, deterministic, fully resolved
- Specify render node fields and paint semantic kinds
- Define logical text, image, and vector content models (not shaping/decoding)
- Specify render ordering and clipping references
- Embed **Resolved Geometry Model (RGM)** interchange (IR-5) required by geometry references
- Define `RENDER_*` validation errors and RM invariants
- Define **Render Capabilities** for graceful renderer degradation
- Provide canonical JSON examples for golden IR tests

---

## Non-goals

RFC-006 MUST NOT define:

| Topic | Owner |
|-------|-------|
| PDF operators, HTML DOM, SVG elements, Canvas API | Renderer implementations |
| Backend render trees | Per-renderer (ADR-015) |
| Font loading, glyph shaping, line breaking | RFC-012 / implementation |
| Image decoding, transcoding | RFC-011 / implementation |
| Layout algorithms (flow, grid, flex) | RFC-002 + implementation |
| Constraint solving | Implementation (post-RCM) |
| Binding expression evaluation | RFC-009 (RM consumes results) |
| Pagination page-break algorithms | RFC-010 |
| Painting, color management, device pixels | RFC-008 renderers |

Link: [Phase 0 Non-Goals](../../phase-0/08-non-goals.md).

---

## Background

Browser engines separate DOM → CSSOM → layout → **paint tree** → GPU. VDE separates Document → IR-1…5 → **Render Model** → backend tree → output. The Render Model is the paint-tree equivalent — semantic, not device-specific.

MyOPIP merged layout, style, and drawing into `visual_layout`. RFC-006 completes the compiler by producing the first artifact renderers consume: `render_model.json`.

See [Terminology Mapping](../../phase-0/04-terminology-mapping.md) · [PIPELINE_SPECIFICATION.md](../../PIPELINE_SPECIFICATION.md).

---

## Terminology

Phase 0 / prior RFC terms (not redefined):

[Document](../../phase-0/03-glossary.md#document) · [Element](../../phase-0/03-glossary.md#element) · [Page](../../phase-0/03-glossary.md#page) · [Style](../../phase-0/03-glossary.md#style) · [Layout](../../phase-0/03-glossary.md#layout) · [Asset](../../phase-0/03-glossary.md#asset) · [Plugin](../../phase-0/03-glossary.md#plugin)

**Sub-terms introduced in RFC-006:**

| Term | Meaning |
|------|---------|
| **Render Model (RM)** | IR-6 output — fully resolved renderer-independent draw snapshot |
| **Render node** | One drawable unit in the Render Model |
| **Paint semantics** | Logical draw kind: text, image, vector, group, clip, … — not backend commands |
| **Geometry reference** | Pointer into embedded RGM geometry entry |
| **Style reference** | Pointer into RSM entry by `source_id` |
| **Render Capability** | Feature a renderer may or may not support (opacity, blend mode, …) |
| **Backend render tree** | Renderer-internal structure — **not** part of VDE specification |
| **Paint order** | Definitive sequence of render nodes for compositing |
| **Resolved content** | Binding-evaluated payload attached to a render node |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Render Model construction MUST consume LLT, RSM, RSMo, RCM, RGM, and bound content without mutating them |
| FR-2 | Render Model MUST produce one RM per document compile |
| FR-3 | Every visible drawable element MUST appear as at least one render node |
| FR-4 | Every render node MUST reference exactly one `source_id` |
| FR-5 | RM MUST NOT contain unresolved bindings, constraints, or layout decisions |
| FR-6 | RM MUST NOT contain backend drawing commands |
| FR-7 | Same IR inputs + same bound content MUST yield identical RM (determinism) |
| FR-8 | RM MUST declare `capabilities_required` for conformance checking |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | RM construction MUST be O(n) in render node count |
| NFR-2 | RM MUST be serializable to canonical JSON (`render_model.json`) for golden tests |
| NFR-3 | RM MUST be immutable once constructed |

---

## §1 Render philosophy

| Principle | Statement |
|-----------|-----------|
| Renderer-independent | No PDF, SVG, HTML, or Canvas specifics |
| Immutable | RM is a snapshot; recompile produces new RM |
| Deterministic | Same inputs → identical `render_model.json` |
| Fully resolved | No bindings, constraints, or layout left open |
| Non-algorithmic | RM composition does not run layout or constraint solvers |
| Non-geometric | RM does not compute bounds — consumes RGM |
| Semantic | Describes *what* to draw, not *how* a backend draws it |
| Compositional | RM = compose(LLT, RSM, RSMo, RCM, RGM, bound_content) |

---

## §2 Compiler pipeline

See [diagrams/render-model-pipeline.md](./diagrams/render-model-pipeline.md).

```
Document (RFC-001)
    ↓
IR-1  LLT   (RFC-002)
IR-2  RSM   (RFC-003)     ← parallel with LLT from document
IR-3  RSMo  (RFC-004)     ← consumes LLT + RSM
IR-4  RCM   (RFC-005)     ← consumes LLT + RSM + RSMo
    ↓
Constraint Resolution (implementation)
    ↓
IR-5  RGM   (§6 — embedded in RM interchange)
    ↓
Binding Evaluation (RFC-009 — bound content input)
    ↓
IR-6  Render Model (RM)   ← RFC-006
    ↓
Backend Render Tree       ← NOT spec (ADR-015)
    ↓
Renderer (RFC-008)
    ↓
Output
```

| Stage | RFC-006 input | RFC-006 output |
|-------|---------------|----------------|
| **Input** | LLT, RSM, RSMo, RCM, RGM, bound content | — |
| **Output** | — | **Render Model (RM)** — `render_model.json` |

---

## §3 Render Model root

### 3.1 Root object

Every Render Model interchange document MUST be a JSON object:

| Field | Required | Type | Semantics |
|-------|----------|------|-----------|
| `rm_version` | MUST | string | RM schema version — `"1.0.0"` for this RFC |
| `document_id` | MUST | string | Matches source document |
| `rgm_version` | MUST | string | Embedded geometry schema version — `"1.0.0"` |
| `geometry` | MUST | object | Embedded RGM snapshot (§6) |
| `pages` | MUST | array | Page partitions with render nodes |
| `capabilities_required` | MUST | array | Capabilities needed to render this document (§13) |
| `metadata` | MAY | object | Compile metadata (timestamp, compiler id) |
| `extensions` | MAY | object | Opaque extension namespace |

### 3.2 Page object

| Field | Required | Type | Semantics |
|-------|----------|------|-----------|
| `page_id` | MUST | string | Matches RFC-001 page id |
| `geometry_id` | MUST | string | Page bounds in `geometry.nodes` |
| `page_index` | MAY | integer | Zero-based sequence for multi-page |
| `paint_order` | MUST | array | Ordered `node_id` values — definitive compositing sequence |
| `stacking_layers` | MAY | array | Overlay/body layer metadata from RSMo |
| `nodes` | MUST | array | Render nodes on this page |
| `metadata` | MAY | object | Page-level render metadata |

---

## §4 Render node

Every render node MUST expose:

| Field | Required | Type | Semantics |
|-------|----------|------|-----------|
| `node_id` | MUST | string | Stable unique id within RM |
| `source_id` | MUST | string | RFC-001 object id (element, container, page) |
| `source_kind` | MUST | enum | `element`, `container`, `page`, `plugin` |
| `plugin_type` | MAY | string | RFC-001 `plugin_type` when `source_kind` is element |
| `kind` | MUST | enum | Paint semantic kind (§5) |
| `geometry_ref` | MUST | object | `{ "geometry_id": "…" }` into §6 |
| `style_ref` | MUST | object | `{ "source_id": "…" }` into RSM |
| `content` | MUST | object | Resolved content (§7–§9) — may be empty for group/clip |
| `visibility` | MUST | enum | `visible`, `hidden`, `collapse` |
| `opacity` | MUST | number | `0.0` … `1.0` — compositing opacity |
| `blend_mode` | MAY | string | Compositing mode — **reserved** v1.0.0 default `normal` |
| `clip_ref` | MAY | object | `{ "clip_id": "…" }` or null |
| `transform_ref` | MAY | object | `{ "transform_id": "…" }` or null |
| `asset_refs` | MUST | array | Asset references used by this node (§10) |
| `paint_index` | MUST | integer | Ordinal within page paint sequence |
| `stacking_layer_id` | MAY | string | References page `stacking_layers` |
| `metadata` | MAY | object | Traceability (label, overlay_repeat, keep_together, …) |
| `extensions` | MAY | object | Plugin-owned render hints |

**Rules:**

1. Every render node references **exactly one** `source_id`.
2. `geometry_ref.geometry_id` MUST resolve in `geometry.nodes`.
3. `style_ref.source_id` MUST resolve in RSM used at compile time.
4. `paint_order` MUST list every visible node's `node_id` exactly once per page.

---

## §5 Paint semantics

Paint semantics describe **logical draw kinds**. They are NOT backend commands.

| Kind | Meaning | Content section |
|------|---------|-----------------|
| `fill` | Filled region | `content.fill` — **reserved** v1.0.0 |
| `stroke` | Stroked path | `content.stroke` — **reserved** v1.0.0 |
| `text` | Text block | `content.text` (§7) |
| `image` | Raster image | `content.image` (§8) |
| `vector` | Vector primitives | `content.vector` (§9) |
| `group` | Composite / plugin container | `content.plugin` or nested refs |
| `clip` | Clip region node | `content.clip` — establishes clip, no pixels |
| `mask` | Opacity mask | **Reserved** — capability `masks` |
| `blend` | Blend container | **Reserved** — capability `blend_modes` |

RFC-006 v1.0.0 MUST support: `text`, `image`, `group`, `clip`.  
RFC-006 v1.0.0 MAY support: `vector`, `fill`, `stroke`.  
RFC-006 v1.0.0 MUST NOT define backend encoding for any kind.

---

## §6 Resolved Geometry Model (embedded RGM)

IR-5 (RGM) is embedded in RM interchange as the `geometry` object until a separate normative RGM RFC is required ([ADR-012](../../phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)).

### 6.1 Geometry root

| Field | Required | Semantics |
|-------|----------|-----------|
| `nodes` | MUST | Array of geometry entries |
| `transforms` | MUST | Transform chain declarations |
| `clips` | MUST | Clip region definitions |

### 6.2 Geometry node

| Field | Required | Semantics |
|-------|----------|-----------|
| `geometry_id` | MUST | Stable id referenced by `geometry_ref` |
| `source_id` | MUST | Matches document object |
| `source_kind` | MUST | `page`, `element`, `container` |
| `bounds` | MUST | `{ x, y, width, height, unit }` — resolved axis-aligned rect |
| `content_box` | MAY | Inner content rect after padding/margin |
| `transform_id` | MAY | Reference into `transforms` |

### 6.3 Transform entry

| Field | Required | Semantics |
|-------|----------|-----------|
| `transform_id` | MUST | Stable id |
| `kind` | MUST | `identity`, `translate`, `rotate`, `scale`, `matrix` |
| `space_id` | MUST | RFC-004 space reference |
| `params` | MAY | Kind-specific parameters — numeric, resolved |

### 6.4 Clip entry

| Field | Required | Semantics |
|-------|----------|-----------|
| `clip_id` | MUST | Stable id |
| `geometry_id` | MAY | Clip to geometry bounds |
| `kind` | MUST | `rect`, `path` — **path reserved** v1.0.0 |
| `inset` | MAY | Margin inset clip |

RFC-006 does **not** define clip intersection algorithms.

---

## §7 Text model

Logical text representation only. No font shaping. No glyph layout.

### 7.1 `content.text`

| Field | Required | Semantics |
|-------|----------|-----------|
| `resolved_string` | MUST | Final Unicode string after binding |
| `typography_ref` | MUST | `{ "source_id": "…" }` — RSM typography |
| `alignment` | MUST | `start`, `end`, `center`, `justify` |
| `writing_direction` | MUST | `ltr`, `rtl`, `ttb`, `btt` |
| `line_height_ref` | MAY | Reference to resolved line height in RSM |
| `overflow` | MAY | `clip`, `visible`, `ellipsis` — **ellipsis reserved** |

Renderers perform shaping. RM carries the resolved string and style references only.

---

## §8 Image model

No decoding. References only.

### 8.1 `content.image`

| Field | Required | Semantics |
|-------|----------|-----------|
| `asset_ref` | MUST | `{ "asset_id": "…" }` — RFC-001 assets |
| `fit_mode` | MUST | `fill`, `contain`, `cover`, `none`, `scale_down` |
| `crop_mode` | MUST | `none`, `center`, `top`, `bottom`, `left`, `right` |
| `scaling_intent` | MAY | `lock_aspect_ratio`, `stretch`, `fill_bounds` |
| `alt_text` | MAY | Accessibility string — resolved |

---

## §9 Vector model

Generic vector primitives. No SVG path syntax. No PDF path operators.

### 9.1 `content.vector`

| Field | Required | Semantics |
|-------|----------|-----------|
| `primitives` | MUST | Array of logical primitives |
| `fill_ref` | MAY | RSM fill reference |
| `stroke_ref` | MAY | RSM stroke reference |

### 9.2 Primitive entry

| Field | Required | Semantics |
|-------|----------|-----------|
| `primitive_kind` | MUST | `rect`, `ellipse`, `line`, `polyline`, `polygon`, `path` |
| `points` | MAY | Array of `{ x, y }` in geometry space — **path reserved** v1.0.0 |
| `params` | MAY | Kind-specific dimensions |

Vector support is **optional** at renderer level (capability `vector`).

---

## §10 Render ordering

| Concept | Definition |
|---------|------------|
| **Paint order** | Total order of `node_id` in `page.paint_order` |
| **Paint index** | Integer on each node — MUST match paint_order position |
| **Stacking layers** | Optional grouping from RSMo overlay semantics |
| **Z-order** | Encoded in paint order — not a separate sort at render time |

Rules:

1. Parent clips MUST appear before clipped children in paint order, OR children MUST declare `clip_ref`.
2. Overlay layers MUST paint after body layers unless RSMo specifies otherwise.
3. RM composition MUST produce deterministic paint order for identical IR inputs.

No renderer commands. Ordering is data only.

---

## §11 Clipping

| Concept | Definition |
|---------|------------|
| **Clip reference** | `clip_ref` on render node → `geometry.clips[]` |
| **Inherited clip** | Child inherits parent clip via RSMo + paint tree composition |
| **Clip node kind** | `kind: "clip"` render node establishes region |

RFC-006 defines clip **references** only. Clip intersection and path clipping are renderer responsibilities.

---

## §12 Asset references

| Field | Semantics |
|-------|-----------|
| `asset_id` | Key into RFC-001 `assets` or resolved asset registry |
| `role` | `content`, `background`, `mask`, `font` — **mask reserved** |

RM MUST NOT embed binary asset data. RM MUST NOT load assets. Renderers resolve `asset_id` via RFC-011.

`asset_refs` on each node lists assets that node requires for rendering.

---

## §13 Render Capability model

Renderers declare supported capabilities. RM declares required capabilities. Mismatch produces `RENDER_CAPABILITY_UNSUPPORTED` (warning or error per renderer policy).

### 13.1 Capability levels

| Level | Meaning |
|-------|---------|
| `required` | Renderer MUST support or fail |
| `optional` | Renderer MAY degrade gracefully |
| `future` | Not required in v1.0.0 conformance |

### 13.2 Standard capabilities

| Capability | Level | Semantics |
|------------|-------|-----------|
| `text` | Required | Text nodes with typography refs |
| `images` | Required | Image nodes with asset refs |
| `opacity` | Required | Per-node opacity compositing |
| `clip` | Required | Rectangular clip references |
| `multi_page` | Required | Multiple `pages[]` entries |
| `vector` | Optional | Vector primitive nodes |
| `blend_modes` | Optional | Non-normal `blend_mode` |
| `masks` | Optional | Mask nodes |
| `filters` | Optional | Blur/shadow filters — **future** |
| `variable_fonts` | Future | Variable font axes |
| `plugin_content` | Required | Plugin `content.plugin` payloads |

### 13.3 `capabilities_required` entry

```json
{ "capability": "opacity", "level": "required" }
```

See [CONFORMANCE.md](../../CONFORMANCE.md) for renderer conformance declaration.

---

## §14 Validation

### 14.1 Error categories

Render Model validation errors use prefix **`RENDER_`**.

| Code | Condition |
|------|-----------|
| `RENDER_INVALID_VERSION` | Unknown `rm_version` |
| `RENDER_MISSING_GEOMETRY` | `geometry_ref` does not resolve |
| `RENDER_MISSING_STYLE` | `style_ref` does not resolve in RSM |
| `RENDER_MISSING_CONTENT` | Required content section absent for kind |
| `RENDER_UNRESOLVED_BINDING` | Content contains binding placeholder |
| `RENDER_UNRESOLVED_CONSTRAINT` | Constraint reference in RM |
| `RENDER_DUPLICATE_NODE_ID` | Duplicate `node_id` |
| `RENDER_ORPHAN_SOURCE` | `source_id` not in document |
| `RENDER_PAINT_ORDER_MISMATCH` | `paint_index` ≠ paint_order position |
| `RENDER_INVALID_OPACITY` | Opacity outside 0…1 |
| `RENDER_INVALID_KIND` | Unknown paint kind |
| `RENDER_MISSING_ASSET` | `asset_ref` not in document assets |
| `RENDER_CAPABILITY_UNSUPPORTED` | Renderer lacks required capability |
| `RENDER_CLIP_UNRESOLVED` | `clip_ref` does not resolve |
| `RENDER_TRANSFORM_UNRESOLVED` | `transform_ref` does not resolve |

Validation MUST abort RM consumption before backend render tree construction ([ADR-010](../../phase-0/adr/ADR-010-validation-before-rendering.md)).

---

## §15 Render invariants

| ID | Invariant |
|----|-----------|
| RM-1 | Render Model is immutable once constructed |
| RM-2 | Every render node references exactly one `source_id` |
| RM-3 | Every render node references valid geometry in embedded RGM |
| RM-4 | Every render node references resolved style in RSM |
| RM-5 | Render Model contains no unresolved bindings |
| RM-6 | Render Model contains no unresolved constraints |
| RM-7 | Render Model contains no layout algorithm state |
| RM-8 | Render Model contains no backend drawing commands |
| RM-9 | Paint order is total and deterministic for visible nodes |
| RM-10 | Same IR inputs + bound content → identical RM |

Link: [Engine Invariants](../../phase-0/10-engine-invariants.md) · ADR-001 · ADR-004 · ADR-015.

---

## Architecture — composition

Render Model construction is **composition**, not computation:

```
FOR each page in LLT:
  FOR each drawable node in hierarchy (filtered by visibility):
    CREATE render node:
      geometry_ref ← RGM node for source_id
      style_ref    ← RSM entry for source_id
      content      ← bound content for source_id
      clip_ref     ← RSMo clip + RGM clip
      transform_ref← RGM transform
      paint_index  ← from RSMo stacking + LLT overlay order
EMIT capabilities_required from used features
```

Implementation details vary. Output MUST satisfy RM schema and invariants.

---

## Data model — content variants

### Plugin content

```json
"content": {
  "plugin": {
    "plugin_type": "medicines",
    "resolved_payload": { }
  }
}
```

Plugin payloads are opaque to core RM schema except `plugin_type`. RFC-007 defines plugin render contracts.

### Group content

Group nodes (`kind: "group"`) MAY contain `content.group.children` as array of `node_id` references — **optional** v1.0.0; flat `paint_order` is sufficient.

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| IR-6 named Render Tree | Conflates spec IR with backend trees (ADR-015) |
| Separate RGM RFC before RM | Blocks RFC-006; RGM embedded until proven insufficient |
| RM embeds full RSM/RSMo | Duplication; references by id sufficient |
| Per-renderer RM variants | Breaks golden IR conformance |

---

## Security

RM MUST NOT embed executable content. Plugin payloads MUST be validated per RFC-014. Asset refs MUST not bypass RFC-011 sandboxing.

---

## Performance

RM construction MUST be O(n) in drawable nodes. Embedded RGM size MUST be O(n). Memory proportional to page count × nodes per page.

Link: [Performance Philosophy](../../phase-0/11-performance-philosophy.md).

---

## Testing

| Test type | Description |
|-----------|-------------|
| Golden IR | `source.json` → `expected_render_model.json` in [spec-tests](../../spec-tests/) |
| Invariant | RM-1 … RM-10 |
| Validation | Each `RENDER_*` rule |
| Determinism | Identical RM for identical IR inputs |
| Capability | Fixture documents requiring optional capabilities |

See [CONFORMANCE.md](../../CONFORMANCE.md) — Compiler Level 3.

---

## Migration

MyOPIP `visual_layout` elements map to render nodes via RFC-001 migration → full pipeline → RM. No direct MyOPIP → RM shortcut.

---

## Future work

- Extract embedded RGM to separate RFC-016+ if schema grows
- RFC-009 binding evaluation contract (normative input to RM)
- RFC-010 pagination — multi-page RM splitting rules
- `fill`, `stroke`, `mask`, `blend` paint kinds — v1.1+
- JSON Schema formal definition for `render_model.json`

---

## Open questions

| ID | Status |
|----|--------|
| OQ-1 | Group nesting via `content.group.children` vs flat paint_order only | **Resolved:** flat paint_order sufficient v1.0.0; group children optional |
| OQ-2 | Embed RSM/RSMo vs reference-only | **Resolved:** reference by id; golden tests store full RM |
| OQ-3 | RGM as separate interchange file | **Deferred:** embedded in RM v1.0.0 |

---

## Examples

| File | Description |
|------|-------------|
| [minimal.render_model.json](./examples/minimal.render_model.json) | Single text node |
| [prescription.render_model.json](./examples/prescription.render_model.json) | Medicines plugin + overlay logo |
| [image.render_model.json](./examples/image.render_model.json) | Image fit/crop modes |
| [overlay.render_model.json](./examples/overlay.render_model.json) | Stacking layers + clip |
| [multi-page.render_model.json](./examples/multi-page.render_model.json) | Two pages |

Diagrams: [diagrams/](./diagrams/).

---

## Dependencies on Other RFCs

| Relationship | RFC | Detail |
|--------------|-----|--------|
| **Consumes** | [RFC-001](../RFC-001-document-schema/) | Object ids, assets, pages, plugin_type |
| **Consumes** | [RFC-002](../RFC-002-layout-model/) | **LLT** — hierarchy, overlay, paint order input |
| **Consumes** | [RFC-003](../RFC-003-style-model/) | **RSM** — style_ref targets |
| **Consumes** | [RFC-004](../RFC-004-spatial-model/) | **RSMo** — stacking, clip, space context |
| **Consumes** | [RFC-005](../RFC-005-constraint-model/) | **RCM** — satisfied relationships inform RGM |
| **Consumes** | IR-5 RGM | Embedded geometry (§6) — produced by implementation |
| **Consumes** | [RFC-009](../RFC-009-data-binding/) | Bound content — **deferred**; RM schema ready |
| **Produces** | — | **Render Model (RM)** — IR-6; `render_model.json` |
| **Consumed by** | RFC-008 | ReportLab, HTML, SVG, Canvas renderers |
| **Must not redefine** | RFC-001–005 | Document, LLT, RSM, RSMo, RCM semantics |
| **Must not define** | — | Backend render trees, drawing APIs |

---

## References

- [RFC-001 Document Schema](../RFC-001-document-schema/)
- [RFC-002 Layout Model](../RFC-002-layout-model/)
- [RFC-003 Style Model](../RFC-003-style-model/)
- [RFC-004 Spatial Model](../RFC-004-spatial-model/)
- [RFC-005 Constraint Model](../RFC-005-constraint-model/)
- [ADR-001 Render Model / shared IR](../../phase-0/adr/ADR-001-render-tree-intermediate-representation.md)
- [ADR-012 IR Pipeline Freeze](../../phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)
- [ADR-015 Render Model vs Backend Render Tree](../../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)
- [PIPELINE_SPECIFICATION.md](../../PIPELINE_SPECIFICATION.md)
- [CONFORMANCE.md](../../CONFORMANCE.md)
