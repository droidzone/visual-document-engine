# RFC-004: Spatial Model

| Field | Value |
|-------|-------|
| **Status** | **Accepted** |
| **Author(s)** | VDE Architecture |
| **Created** | 2026-07-05 |
| **Updated** | 2026-07-05 |
| **Supersedes** | — (formerly reserved title *Geometry Engine*) |
| **Superseded by** | — |
| **Phase 0 version** | 1.0 |
| **Spec version** | 1.0.0 |
| **Depends on** | [RFC-001](../RFC-001-document-schema/) (Accepted), [RFC-002](../RFC-002-layout-model/) (Accepted), [RFC-003](../RFC-003-style-model/) (Accepted) |

> **Design specification only.** No production code, pseudocode, public APIs, layout algorithms, constraint solving, or renderer logic.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [RFC-001 § Frozen terminology](../RFC-001-document-schema/README.md#frozen-terminology-rfc-001-onward) and [Glossary](../../phase-0/03-glossary.md) — not redefined here.

---

## Abstract

RFC-004 defines the **spatial model** for VDE: the mathematical model of **space** — coordinate spaces, units, origins, axes, logical regions, transforms, clipping, stacking, and spatial relationships — before constraint solving or rendering. It specifies **spatial identity** for every coordinate space, validation rules, and the **Resolved Spatial Model (RSMo)** output contract consumed by RFC-005. It is **not** a geometry calculation engine; algorithms come later.

The Spatial Model plays the same role in VDE that the **scene graph** plays in modern graphics engines. It defines *where things exist* in abstract space without specifying *how they are painted*.

The **LLT owns hierarchy** (RFC-002). RSMo **annotates** that hierarchy with spatial context — it does not replace or duplicate the layout tree. See [Intermediate Representations (IRs)](../../ARCHITECTURE_CONSISTENCY_REVIEW.md#intermediate-representations-irs).

---

## Motivation

RFC-001 defines `coordinate_space` identifiers. RFC-002 defines logical layout (LLT). RFC-003 defines appearance (RSM). None define the unified spatial framework renderers must share.

Without RFC-004:

- RFC-005 (Constraints) would embed ad hoc coordinate conventions
- ReportLab, HTML, SVG, and Canvas adapters would each reinterpret space differently
- MyOPIP's top-left vs bottom-left origin drift would recur silently

RFC-004 is the pivot from **describing documents** to **defining space**. If this RFC is correct, every renderer should agree on geometry derived from the same spatial model.

---

## Goals

- Define space as mathematical, renderer-independent, and deterministic
- Specify the coordinate **space hierarchy** with stable **spatial identity**
- Define logical rectangles, transforms, clipping, stacking, and spatial relationships
- Produce a **Resolved Spatial Model (RSMo)** from LLT (+ RSM hints)
- Define validation rules for spatial structure
- Remain free of matrices, numeric conversion formulas, layout algorithms, and painting

---

## Non-goals

RFC-004 MUST NOT define:

| Topic | Owner |
|-------|-------|
| Flow layout algorithms | Implementation / RFC-010 interaction |
| Constraint solving | RFC-005 |
| Pagination, widows, orphans | RFC-010 |
| Text layout, line breaking | RFC-012 / implementation |
| Painting, render commands | RFC-006, RFC-008 |
| Collision detection, optimization, caching | Implementation |
| Transformation matrices, numeric conversion | Implementation |
| Binding evaluation | RFC-009 |

Link: [Phase 0 Non-Goals](../../phase-0/08-non-goals.md).

---

## Background

MyOPIP stored canvas coordinates implicitly and transformed at render time for ReportLab. RFC-001 introduced explicit `coordinate_space` on pages and elements. RFC-004 generalizes this into a full spatial hierarchy: World → Document → Page → Container → Local → Transformed → Viewport.

See [Terminology Mapping](../../phase-0/04-terminology-mapping.md) and [RFC-001 §11 Coordinate spaces](../RFC-001-document-schema/README.md#coordinate-spaces-11).

---

## Terminology

Phase 0 / RFC-001 terms used (not redefined):

[Coordinate Space](../../phase-0/03-glossary.md#coordinate-space) · [Geometry](../../phase-0/03-glossary.md#geometry) · [Bounding Box](../../phase-0/03-glossary.md#bounding-box) · [Page](../../phase-0/03-glossary.md#page) · [Container](../../phase-0/03-glossary.md#container) · [Element](../../phase-0/03-glossary.md#element) · [Overlay](../../phase-0/03-glossary.md#overlay) · [Layout](../../phase-0/03-glossary.md#layout)

RFC-001 frozen field: `coordinate_space`.

**Sub-terms introduced in RFC-004** (spatial-layer only):

| Term | Meaning |
|------|---------|
| **Spatial model** | The complete abstract model of space for one document |
| **Resolved Spatial Model (RSMo)** | IR-3 output: spatial annotations on LLT nodes — spaces, regions, transforms, clips |
| **Spatial identity (`space_id`)** | Stable identifier for a coordinate space — transforms reference spaces, not objects |
| **Inherited spatial context** | Cumulative space + transform + clip + available region from ancestors |
| **Spatial token** | Named symbolic spatial reference (e.g. `PageMargin`, `SafeArea`) — origin undefined here |
| **Space kind** | Classification: `world`, `document`, `page`, `container`, `local`, `transformed`, `viewport` |
| **Spatial node** | RSMo entry binding a document object to a `space_id` |
| **Logical region** | Named box (content, padding, margin, clip) without numeric extent in this RFC |
| **Stacking context** | Logical grouping for z-order (overlay band, document body, …) |
| **Transform declaration** | Semantic transform attached to a space — not a matrix |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Spatial resolution MUST consume a valid LLT (RFC-002) |
| FR-2 | Spatial resolution MAY consult RSM (RFC-003) for region semantics only |
| FR-3 | Spatial resolution MUST produce one RSMo per document |
| FR-4 | Every LLT node MUST map to exactly one primary `space_id` in RSMo |
| FR-5 | Every `space_id` MUST have stable identity for the document lifetime |
| FR-6 | RSMo MUST NOT contain render commands, binding values, or resolved content |
| FR-7 | Same LLT + same RSM MUST yield identical RSMo (determinism) |
| FR-8 | Space hierarchy MUST be acyclic |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | RSMo construction MUST be O(n) in LLT node count |
| NFR-2 | RSMo MUST be serializable to canonical JSON interchange format for golden tests |

---

## Spatial invariants

These invariants MUST hold for every valid RSMo. RFC-005 and RFC-006 MAY assume them.

| ID | Invariant |
|----|-----------|
| SPAT-1 | Every spatial node belongs to exactly one primary coordinate space |
| SPAT-2 | Every coordinate space has at most one parent space (except `world_space`) |
| SPAT-3 | Space hierarchy is acyclic |
| SPAT-4 | Transform declarations are immutable once RSMo is constructed |
| SPAT-5 | Coordinate spaces are distinct conceptual frames — they do not "overlap" as identities |
| SPAT-6 | RSMo MUST NOT contain renderer backend state |
| SPAT-7 | RSMo MUST NOT contain constraint solutions or numeric bounding boxes (v1.0.0 spec level) |
| SPAT-8 | Spatial resolution MUST NOT mutate LLT, RSM, or source document |
| SPAT-9 | `space_id` values MUST be stable and unique within a document |
| SPAT-10 | Transforms reference `space_id` / `transform_id` — not transient object handles |

Link: [Engine Invariants](../../phase-0/10-engine-invariants.md).

---

## Architecture

### 1. Spatial philosophy

| Principle | Statement |
|-----------|-----------|
| Mathematical | Space is defined abstractly before pixels |
| Renderer-independent | No PDF/HTML/Canvas coordinate assumptions in the model |
| Deterministic | Same inputs → same RSMo |
| Immutable | RSMo is a snapshot; changes require re-resolution |
| Pre-rendering | Space exists before painting (RFC-006) |
| Transformable | Spaces may declare semantic transforms |
| Nested | Child spaces inherit context from parent spaces |
| Identity-first | Every space has a stable `space_id` for debugging and incremental layout |

### 2. Spatial pipeline

See [diagrams/spatial-pipeline.md](./diagrams/spatial-pipeline.md).

```
Logical Layout Tree (RFC-002)
    ↓
Spatial Resolution (RFC-004)  ← this RFC
    ↓
Resolved Spatial Model (RSMo)
    ↓
Constraint Resolution (RFC-005)
    ↓
Render Tree (RFC-006)
```

| Stage | RFC-004 input | RFC-004 output |
|-------|---------------|----------------|
| **Input** | LLT; optional RSM for padding/clip/overflow semantics | — |
| **Output** | — | **Resolved Spatial Model (RSMo)** |

RSM is parallel input — it does not define coordinate spaces but informs logical regions (padding box, clip box).

RFC-004 does **not** solve constraints, run flow algorithms, or paint.

---

## Data model

### 3. Coordinate spaces

The heart of RFC-004. See [diagrams/coordinate-spaces.md](./diagrams/coordinate-spaces.md).

| Space | Purpose | Ownership | Origin | Inheritance | Lifetime | Parent relationship |
|-------|---------|-----------|--------|-------------|----------|---------------------|
| **World Space** | Universal root for multi-document / editor canvas | Engine | Engine-defined | — | Session | Root (conceptual) |
| **Document Space** | One VDE document's root frame | Document | Top-left (default) | Unit, axis from document defaults | Document | Child of World |
| **Page Space** | One printable page | Page | Top-left (RFC-001 v1) | Document unit/axis | Per page | Child of Document |
| **Container Space** | Layout region owned by container | Container | Top-left of container | Page unit/axis; may override origin via ADR | Container lifetime | Child of Page or Container |
| **Local Space** | Element-local frame (rich text runs, nested content) | Element | Top-left of element | Container space | Element | Child of Container |
| **Transformed Space** | Space after semantic transform applied | Transform declaration | Inherited from source space | Full transform chain from parent | Bound to transform | Child of source space |
| **Viewport Space** | Visible subset for preview / partial render | Viewport declaration | Inherited from page | Clip of parent | Viewport session | Derived from Page or Document |

**Spatial identity:** Each space MUST declare `space_id` (e.g. `page_1_space`, `body_space`, `signature_space`). RFC-001 `layout.coordinate_space` MUST reference an existing `space_id` when numeric positions appear in later phases.

**No numbers in this RFC:** Origins, extents, and transforms are **semantic** only here.

---

### 4. Spatial hierarchy

| Concept | Definition |
|---------|------------|
| **Parent space** | The coordinate frame in which a child space is embedded |
| **Child space** | A space with `parent_space_id` referencing its parent |
| **Nested spaces** | Container → child container → element local — tree aligned with LLT |
| **Transform inheritance** | Transformed spaces inherit parent's transform chain declaration |
| **Coordinate conversion** | Conceptual mapping from child to ancestor spaces — see [Coordinate conversion contract](#coordinate-conversion-contract) |
| **Space identity** | Stable `space_id`; survives re-layout if document structure unchanged |

Space tree parallels LLT but adds transformed and viewport spaces not present in LLT.

---

### 4.1 Spatial inheritance

**Inherited spatial context** is the cumulative spatial environment passed from ancestor to descendant. Every child inherits its parent's context unless explicitly overridden.

| Inherited property | Semantics |
|--------------------|-----------|
| **Space** | Child is embedded in parent's coordinate space (`parent_space_id`) |
| **Transform** | Parent transform declarations compose into child's inherited transform chain |
| **Clip** | Parent clip regions constrain child unless child declares independent clip |
| **Available region** | Remaining logical region after parent reservations (overlay bands, margins) |

**Example:** A page declares 90° rotation at page space. Every descendant container and element inherits that rotation context until overridden at a lower space.

```
Page (rotation declared)
    ↓ inherited by all descendants
Container
    ↓ inherits page rotation + container offset
Element
    ↓ inherits full chain
```

**Rules:**

1. Inheritance flows **down** the LLT-aligned space tree only — not across siblings.
2. Child overrides affect **only** the child's subtree.
3. Inherited context is **semantic** — numeric composition is implementation (RFC-005).
4. RSMo MUST record inherited context references on each node (`inherited_from_space_id`, `clip_inherits_from`, …).

No mathematics — inheritance semantics only.

---

### 4.2 Spatial tokens

**Spatial tokens** are first-class named symbols for spatial concepts — parallel to [style tokens](../RFC-003-style-model/README.md) in RFC-003.

| Token (examples) | Intended use |
|------------------|--------------|
| `PageMargin` | Page inset region |
| `HeaderBand` | Header overlay band height/region |
| `FooterBand` | Footer overlay band |
| `ContentWidth` | Body content width |
| `SafeArea` | Printable safe region |
| `BleedArea` | Bleed region (reserved print) |

A spatial property MAY reference `{ "token": "PageMargin" }` instead of a literal measurement.

RFC-004 establishes that the spatial model **can reference spatial tokens**. It does **not** define where tokens are declared (future Theme RFC, master pages, page templates).

Spatial tokens and style tokens are distinct namespaces.

---

### 5. Units (logical)

| Unit | Meaning |
|------|---------|
| `pt` | Points — print default (RFC-001) |
| `mm` | Millimeters |
| `in` | Inches |
| `px` | Logical pixels — device-independent |
| `diu` | Device-independent unit — generic logical unit |
| **Future** | `cm`, `q`, `pc` — **reserved** |

RFC-004 does **not** define conversion formulas between units.

---

### 6. Origins (logical)

| Origin | Meaning |
|--------|---------|
| `top_left` | Origin at top-left corner (RFC-001 v1 required) |
| `bottom_left` | Origin at bottom-left (PDF native — renderer maps) |
| `center` | Origin at center of space |
| `custom` | **Reserved** — anchor-defined origin |

Semantic only — no coordinate calculations.

---

### 7. Axes (logical)

| Axis | Convention |
|------|------------|
| **X** | Horizontal axis |
| **Y** | Vertical axis |
| **Positive X** | Rightward (LTR default) |
| **Positive Y** | `y_axis: down` (RFC-001) or `up` (PDF-style spaces) |
| **Z** | **Reserved** — depth / stacking axis for future 3D |
| **RTL** | Positive X MAY be mirrored logically in `text.direction: rtl` spaces — spatial declaration only; mirroring math deferred |

---

### 8. Rectangles (logical)

Logical regions — not numeric rects in RSMo v1.0.0. See [diagrams/box-model.md](./diagrams/box-model.md).

| Region | Definition |
|--------|------------|
| **Bounds** | Outermost logical extent of an object |
| **Frame** | Layout position shell — alias for border box edge |
| **Content box** | Area for content |
| **Padding box** | Content + padding (from RSM) |
| **Border box** | Padding + border |
| **Margin box** | Border + margin (margin from RFC-001 `layout.margin`) |
| **Clip box** | Region subject to clipping |

---

### 9. Transform model (conceptual)

| Transform | Semantic meaning |
|-----------|------------------|
| **Translation** | Offset from parent space origin |
| **Rotation** | Rotation around transform origin |
| **Scaling** | Uniform or non-uniform scale |
| **Reflection** | Mirror across axis |
| **Skew** | Shear transform |
| **Composite** | Ordered chain of transforms |
| **Hierarchy** | Transforms apply to spaces; child spaces inherit composed declaration |

**No matrices. No math.** Implementation assigns numeric representation.

Transform declarations use `transform_id` and reference `space_id`.

---

### 10. Bounding regions

| Region | Definition |
|--------|------------|
| **Bounding rectangle** | Smallest axis-aligned logical box containing an object's visual output |
| **Visual bounds** | Includes effects extending outside layout box (shadow reserved) |
| **Logical bounds** | Layout + style boxes without renderer measurement |
| **Interaction bounds** | Hit-test region — editor concern; preserved for adapters |
| **Clip bounds** | Active clip region for object subtree |

Numeric bounds assigned in implementation phase — not RSMo v1.0.0 interchange fields.

---

### 11. Clipping (conceptual)

| Concept | Definition |
|---------|------------|
| **Clip region** | Logical region beyond which content is not visible |
| **Nested clips** | Child clip intersects parent clip |
| **Inherited clips** | Child spaces inherit parent clip unless overridden |
| **Overflow clipping** | Derived from RFC-002 overflow + RSM — `visible`, `hidden`, `clip` |

No clipping algorithms.

---

### 12. Stacking (logical)

| Concept | Definition |
|---------|------------|
| **Z-order** | Relative front-to-back order among siblings |
| **Stacking context** | Isolated stacking group (`overlay_page_band`, `document_body`, …) |
| **Overlay layers** | Overlay containers (RFC-002) form distinct stacking contexts |
| **Painting order** | **Owned by RFC-006** — RSMo declares logical order only |

RFC-001 `layout.z_index` is interpreted as logical stacking key — numeric paint sort deferred to RFC-006.

---

### 13. Available space (spatial interpretation)

Spatial reading of RFC-002 available space concepts:

| Concept | Definition |
|---------|------------|
| **Remaining space** | Parent region not yet occupied by prior siblings |
| **Occupied space** | Region claimed by laid-out siblings |
| **Reserved space** | Region held for overlay/footer bands |
| **Infinite space** | Unbounded along an axis (theoretical) |
| **Unknown space** | Extent not yet resolved — placeholder for constraint phase |

Semantic labels only — numeric assignment is RFC-005 / implementation.

---

### 14. Spatial relationships (logical)

| Relationship | Meaning |
|--------------|---------|
| **Contains** | A's region fully encloses B |
| **Intersects** | A and B overlap |
| **Adjacent** | A and B share edge, no overlap |
| **Overlaps** | Partial intersection |
| **Touches** | Boundaries meet at edge or point |
| **Disjoint** | No intersection |
| **Coincident** | Identical logical region |

No intersection algorithms.

---

### 15. Transform hierarchy

Document structure alignment:

```
Document Space
    ↓
Page Space
    ↓
Container Space (chain)
    ↓
Element Local Space
    ↓
Transformed Space (if transform declared)
```

Transform inheritance flows down the space tree. Coordinate conversion walks up via [coordinate conversion contract](#coordinate-conversion-contract).

Matches RFC-001: page → container chain → element `layout.position` → `style.transform` → `style.rotation` — **composition order** defined here as semantic chain; numeric composition deferred.

---

### 16. Spatial output — Resolved Spatial Model (RSMo)

RFC-004 **produces** the RSMo. RFC-005 **consumes** it.

#### Abstract data model

The RSMo is an **abstract, immutable annotation layer** over the LLT: coordinate space definitions plus per-node spatial bindings. It is **not** a replacement hierarchy — the LLT remains authoritative for document structure.

> JSON is the **canonical interchange format** for examples and golden tests. Implementations MAY use other internal representations provided they preserve semantics and satisfy [Spatial invariants](#spatial-invariants).

RSMo is **IR-3** in the [Intermediate Representations](../../ARCHITECTURE_CONSISTENCY_REVIEW.md#intermediate-representations-irs) pipeline (LLT → RSM → RSMo).

#### Canonical JSON interchange format

```json
{
  "rsmo_version": "1.0.0",
  "document_id": "<uuid>",
  "spaces": [],
  "transforms": [],
  "clips": [],
  "nodes": []
}
```

| Collection | Purpose |
|------------|---------|
| `spaces[]` | All coordinate spaces with `space_id`, `space_kind`, `parent_space_id` |
| `transforms[]` | Transform declarations referencing `space_id` |
| `clips[]` | Clip declarations referencing `space_id` |
| `nodes[]` | LLT/RFC-001 objects bound to spaces |

| Node field | Required | Description |
|------------|----------|-------------|
| `source_id` | MUST | RFC-001 / LLT object id |
| `source_kind` | MUST | `page`, `container`, `element` |
| `space_id` | MUST | Primary coordinate space |
| `parent_space_id` | MAY | Denormalized parent for debugging |
| `layout_role` | MAY | From LLT |
| `regions` | MAY | Logical region labels |
| `stacking_context` | MAY | Stacking group |
| `available_space` | MAY | Semantic available space label |

#### What RSMo excludes (v1.0.0 spec)

RSMo MUST NOT contain: numeric `x`/`y`/`width`/`height` (interchange v1.0.0), render commands, binding values, constraint solutions, transformation matrices, paint order beyond logical keys.

*Note:* Implementation artifacts downstream of RSMo MAY attach numeric geometry; that is not RSMo v1.0.0 interchange.

Examples: [examples/](./examples/) (`*.rsmo.json`).

---

### 17. Validation

Errors use category `spatial` ([Error Model](../../phase-0/15-error-model.md)).

| Code | Severity | Condition |
|------|----------|-----------|
| `SPACE_UNKNOWN_SPACE_ID` | error | Reference to undefined `space_id` |
| `SPACE_DUPLICATE_SPACE_ID` | error | Two spaces share same `space_id` |
| `SPACE_CYCLE` | error | Space parent chain forms cycle |
| `SPACE_UNKNOWN_PARENT` | error | `parent_space_id` not in `spaces[]` |
| `SPACE_INVALID_KIND` | error | Unknown `space_kind` |
| `SPACE_ORPHAN_NODE` | error | LLT node missing from RSMo |
| `SPACE_INVALID_TRANSFORM` | error | Transform references unknown space |
| `SPACE_ILLEGAL_ORIGIN` | error | Origin incompatible with parent space rules |
| `SPACE_NEGATIVE_DIMENSION` | error | Declared dimension is negative when implementation validates numeric phase |
| `SPACE_RESERVED_UNIT` | warning | Unit reserved for future RFC |
| `SPACE_NODE_MULTIPLE_PRIMARY` | error | Node assigned more than one primary space |
| `SPACE_CLIP_CYCLE` | error | Clip inheritance cycle |

Validation MUST NOT mutate LLT, RSM, or document.

---

## Coordinate conversion contract

See [diagrams/coordinate-conversion.md](./diagrams/coordinate-conversion.md).

Conversion walks **from child toward ancestors**:

```
Local → Container → Page → Document → World
```

Viewport is a **projection** of Page (or Document) space — not an additional ancestor.

| Step | Semantics |
|------|-----------|
| Local → Container | Apply element placement + local transform declaration |
| Container → Page | Apply container offset in page space |
| Page → Document | Apply page index offset (multi-page) |
| Document → World | Apply document placement on editor canvas |

**No mathematics.** Each step references `space_id` and optional `transform_id`. Implementations MUST produce identical results given identical RSMo (determinism).

---

## Reserved future features

MUST NOT appear in RSMo v1.0.0. Semantics reserved:

| Feature | Reserved concept |
|---------|------------------|
| 3D | `space_kind: volume`, Z axis |
| Perspective | `transform.perspective` |
| Animation | `transform.animation_path` |
| Motion paths | `motion_path_ref` |
| Camera | `camera_space` |
| Viewports (multi) | `viewport_id` arrays |
| Zoom | `viewport.zoom` |
| Printing bleed | `page.bleed_box` |
| Crop marks | `page.crop_marks` |
| Safe areas | `page.safe_area` |

---

## APIs

**Not applicable.** RFC-004 is a logical specification only.

---

## Algorithms

**Not applicable.** RFC-004 defines the spatial **model**, not algorithms. Spatial resolution MUST be O(n) (NFR-1).

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Title "Geometry Engine" | Too implementation-oriented; RFC defines mathematical model of space, not calculations |
| Embed spatial model in RFC-005 | Couples constraints to coordinate conventions |
| Numeric geometry in RSMo interchange | Blurs spec vs implementation; v1.0.0 RSMo is logical |
| Transforms on objects not spaces | Harder to debug, visualize, and incrementally update |
| Skip World/Document spaces | Needed for editor multi-document and future composition |
| Name output "Resolved Spatial Tree" | Space annotates LLT hierarchy; **RSMo** is an annotation model, not a spatial tree |

---

## Security

RSMo construction inherits document size limits (RFC-001 VAL-100+). Spatial resolution MUST NOT evaluate bindings or fetch external resources.

---

## Performance

RSMo construction MUST be O(n) (NFR-1). RSMo size is O(n) in LLT nodes + spaces.

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | Each `SPACE_*` validation rule (§17) |
| Golden | LLT (+ RSM) → canonical RSMo JSON ([examples/](./examples/)) |
| Determinism | Same input → identical RSMo |
| Invariant | SPAT-* invariants |
| Identity | Stable `space_id` across re-resolution |
| Hierarchy | Cycle detection fixtures |

---

## Migration

MyOPIP canvas coordinates map to `page_1_space` with `origin: top_left`, `y_axis: down`. ReportLab bottom-left output is a **renderer mapping** — not a document space change. Migration tests SHOULD assert RSMo space identities for MyOPIP fixtures.

---

## Future work

- Numeric geometry attachment format (post-RSMo artifact — ADR)
- RFC-001 alignment: document root `spaces[]` registry
- 3D and perspective (reserved)
- Incremental spatial update using `space_id`

---

## Resolved decisions

| ID | Decision |
|----|----------|
| **OQ-1** | RSMo v1.0.0 interchange MUST NOT include numeric bounds. Use separate `GeometrySnapshot` artifact (future ADR) for numeric golden tests. |
| **OQ-2** | `world_space` is **optional** — implicit root when absent (single-document print). |
| **Arch-1** | Output renamed from "Resolved Spatial Tree (RSpt)" to **Resolved Spatial Model (RSMo)** — space annotates LLT; hierarchy unchanged. |
| **Arch-2** | **Spatial inheritance** (§4.1) — inherited spatial context for space, transform, clip, available region. |
| **Arch-3** | **Spatial tokens** (§4.2) reserved — `PageMargin`, `SafeArea`, etc.; origin deferred to Theme/master page RFCs. |
| **Arch-4** | LLT, RSM, RSMo collectively named **Intermediate Representations (IRs)** — see [Architecture Consistency Review](../../ARCHITECTURE_CONSISTENCY_REVIEW.md). |

**Abbreviation note:** **RSM** = Resolved Style Model (RFC-003). **RSMo** = Resolved Spatial Model (RFC-004). Distinct namespaces.

---

## Examples

| File | Description |
|------|-------------|
| [nested-spaces.rsmo.json](./examples/nested-spaces.rsmo.json) | Document → page → container → local |
| [overlay-space.rsmo.json](./examples/overlay-space.rsmo.json) | Overlay layers + body stacking contexts |
| [absolute-space.rsmo.json](./examples/absolute-space.rsmo.json) | Absolute positioning space |
| [flow-space.rsmo.json](./examples/flow-space.rsmo.json) | Flow available/occupied space semantics |
| [transform-hierarchy.rsmo.json](./examples/transform-hierarchy.rsmo.json) | Composite transforms on spaces |
| [clip-hierarchy.rsmo.json](./examples/clip-hierarchy.rsmo.json) | Nested clip inheritance |
| [container-transform.rsmo.json](./examples/container-transform.rsmo.json) | Container → transformed space + spatial identity |

Diagrams: [diagrams/](./diagrams/).

---

## Dependencies on Other RFCs

| Relationship | RFC | Detail |
|--------------|-----|--------|
| **Consumes** | [RFC-001](../RFC-001-document-schema/) | `coordinate_space`, `layout.margin`, `layout.position`, `layout.z_index`, pages, containers |
| **Consumes** | [RFC-002](../RFC-002-layout-model/) | **LLT** — spatial tree follows layout hierarchy |
| **Consumes** | [RFC-003](../RFC-003-style-model/) | **RSM** — padding, overflow, transform declarations (semantic) |
| **Produces** | — | **Resolved Spatial Model (RSMo)** — input to RFC-005 |
| **Deferred** | [RFC-005](../RFC-005-constraint-model/) | Consumes RSMo; produces RCM (IR-4) |
| **Deferred** | [RFC-006](../RFC-006-render-tree/) | Painting order; merges resolved geometry + RSM |
| **Deferred** | [RFC-010](../RFC-010-pagination/) | Page breaks affect page space instances |
| **Deferred** | [RFC-012](../RFC-012-font-system/) | Glyph metrics affect content box measurement |
| **Must not redefine** | RFC-001 | `coordinate_space`, `container`, `layout`, `flow_sequence` |
| **Must not redefine** | RFC-002 | LLT, layout roles, logical available space (semantic source) |
| **Must not redefine** | RFC-003 | RSM, style tokens, capability levels |
| **Must not redefine** | RFC-005+ | Constraint grammar, collision, numeric solving |
| **Must not redefine** | RFC-006+ | Render tree, painting |

---

## References

- [RFC-001 Document Schema](../RFC-001-document-schema/)
- [RFC-002 Layout Model](../RFC-002-layout-model/)
- [RFC-003 Style Model](../RFC-003-style-model/)
- [RFC Index](../README.md)
- [System Architecture Overview](../../phase-0/05-system-architecture-overview.md)
- [ADR-002 Separate layout and rendering](../../phase-0/adr/ADR-002-separate-layout-and-rendering.md)
- [ADR-006 Layered pipeline](../../phase-0/adr/ADR-006-layered-pipeline.md)
- [Error Model](../../phase-0/15-error-model.md)
