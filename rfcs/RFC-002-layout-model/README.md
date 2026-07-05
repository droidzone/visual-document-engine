# RFC-002: Layout Model

| Field | Value |
|-------|-------|
| **Status** | **Accepted** |
| **Author(s)** | VDE Architecture |
| **Created** | 2026-07-05 |
| **Updated** | 2026-07-05 |
| **Supersedes** | — |
| **Superseded by** | — |
| **Phase 0 version** | 1.0 |
| **Spec version** | 1.0.0 |
| **Depends on** | [RFC-001 Document Schema](../RFC-001-document-schema/) (Accepted) |

> **Design specification only.** No production code, pseudocode, public APIs, or implementation decisions.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [RFC-001 § Frozen terminology](../RFC-001-document-schema/README.md#frozen-terminology-rfc-001-onward) and [Glossary](../../phase-0/03-glossary.md) — not redefined here.

---

## Abstract

RFC-002 defines the **logical layout model** for VDE: what layout *means* before any geometry is computed. It specifies container kinds (absolute, flow, overlay, grid, flex), child ordering, available space and intrinsic sizing *as concepts*, overflow and alignment semantics, gap ownership, legal nesting, validation rules, and the **Logical Layout Tree (LLT)** output contract consumed by RFC-004. It is analogous to a CSS formatting model specification — not a renderer or geometry implementation.

The LLT is intentionally analogous to an **Abstract Syntax Tree (AST)** in a compiler. It represents the logical structure of the document before later pipeline stages enrich it with geometry (RFC-004) and rendering information (RFC-006). Like an AST, the LLT is an abstract, immutable tree — not a JSON document first and foremost.

---

## Motivation

[RFC-001](../RFC-001-document-schema/) defines *where* objects live in a document (containers, elements, `flow_sequence`, `layout_participation`). It does not define how those objects participate in layout as a system.

Without RFC-002:

- RFC-004 (Geometry) would embed formatting rules implicitly
- MyOPIP migration semantics (flow vs overlay vs sticky) would leak into geometry
- Independent implementers would produce incompatible layout hierarchies from the same document

RFC-001 is **Accepted**. RFC-002 is the next core RFC in the implementation gate (RFC-001–006).

---

## Goals

- Define layout as **logical relationships** between **containers** and **elements**
- Specify every **container** kind's purpose, responsibilities, and non-responsibilities
- Produce a deterministic **Logical Layout Tree** from a normalized document
- Define validation rules for layout structure and nesting
- Remain renderer-independent and free of numeric geometry
- Use RFC-001 frozen terminology without renaming

---

## Non-goals

RFC-002 MUST NOT define:

| Topic | Owner |
|-------|-------|
| Coordinates, bounding boxes, rectangles | RFC-004 |
| Transforms, rotation | RFC-004 |
| **Constraint** solving | RFC-005 |
| Collision detection | RFC-004 / RFC-005 |
| **Pagination**, widows, orphans | RFC-010 |
| **Render tree**, painting, PDF/HTML/Canvas/SVG | RFC-006, RFC-008 |
| **Style** resolution (colours, fonts) | RFC-003 |
| **Binding** evaluation | RFC-009 |
| Algorithms, pseudocode, public APIs | Implementation phase |
| Any numeric layout calculations | RFC-004 |

Link: [Phase 0 Non-Goals](../../phase-0/08-non-goals.md).

---

## Background

MyOPIP inferred layout from flat flags (`is_sticky`, `position_mode`, type lists). RFC-001 generalizes this into **containers** and `layout_participation`. RFC-002 specifies the logical formatting model those fields imply — e.g. a **flow** **container** with `flow_sequence` defines sequential block progression; an **overlay** **container** defines page-scoped bands that do not participate in flow.

See [Terminology Mapping](../../phase-0/04-terminology-mapping.md).

---

## Terminology

Phase 0 / RFC-001 terms used (not redefined):

[Container](../../phase-0/03-glossary.md#container) · [Flow](../../phase-0/03-glossary.md#flow) · [Overlay](../../phase-0/03-glossary.md#overlay) · [Group](../../phase-0/03-glossary.md#group) · [Page](../../phase-0/03-glossary.md#page) · [Element](../../phase-0/03-glossary.md#element)

RFC-001 frozen fields used: `flow_sequence`, `layout_participation`, `container` kinds, `behavior`, `extensions`.

**Sub-terms introduced in RFC-002** (layout-layer only):

| Term | Meaning |
|------|---------|
| **Logical Layout Tree (LLT)** | Abstract, immutable tree of layout nodes — output of layout model; no geometry |
| **Layout node** | One node in the LLT; `node_type` is `container` or `element` (reserved kinds in §16.5) |
| **Layout role** | How a child participates in its parent (`flow_child`, `absolute_child`, `overlay_child`, `grid_cell`, `flex_item`) |
| **Overlay layer** | Logical role of an **overlay** **container** (e.g. header, footer, watermark); distinct sibling contexts, not nested overlays |
| **Child ordering mode** | How sibling order is determined (`flow_sequence`, `natural`, `explicit`) |
| **Sizing mode** | Intrinsic sizing intent (`content`, `auto`, `container`, `min`, `max`, `preferred`) — symbolic, not numeric |
| **Available space** | Logical region a container offers children — defined conceptually, measured in RFC-004 |
| **Gap policy** | Who owns gap between siblings (`container_declared`, `none`, `inherit`) |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Layout model MUST consume a normalized document conforming to RFC-001 |
| FR-2 | Layout model MUST produce one LLT per document page |
| FR-3 | LLT MUST preserve stable `source_id` references to document objects |
| FR-4 | Every document **element** MUST appear exactly once in the LLT |
| FR-5 | **Overlay** elements MUST NOT appear under **flow** **containers** in the LLT |
| FR-6 | **Flow** **containers** MUST NOT nest inside **overlay** **containers** |
| FR-7 | LLT MUST NOT contain coordinates, dimensions, or transform values |
| FR-8 | Same normalized document MUST yield identical LLT (determinism) |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | LLT construction MUST be O(n) in container + element count |
| NFR-2 | LLT MUST be serializable to canonical JSON interchange format for golden tests |

---

## Layout invariants

These invariants MUST hold for every valid LLT. RFC-004 and downstream stages MAY assume them without re-validation.

| ID | Invariant |
|----|-----------|
| LLAY-1 | Every page in the LLT has exactly one root layout node |
| LLAY-2 | Every layout node (except the page root) has exactly one parent |
| LLAY-3 | Every document **element** appears exactly once in the LLT |
| LLAY-4 | **Container** ancestry MUST NOT form cycles |
| LLAY-5 | Child ordering within a **container** is deterministic for a given normalized document |
| LLAY-6 | LLT MUST NOT contain geometry (coordinates, dimensions, transforms) |
| LLAY-7 | LLT is immutable once constructed — downstream stages produce new artifacts |
| LLAY-8 | LLT MUST NOT contain renderer state (paint hints, backend flags) |
| LLAY-9 | LLT MUST NOT contain runtime **binding** values or resolved content |
| LLAY-10 | Layout construction MUST NOT mutate the source document |

Link: [Engine Invariants](../../phase-0/10-engine-invariants.md).

---

## Architecture

### 1. Layout philosophy

| Principle | Statement |
|-----------|-----------|
| Logical, not geometric | Layout describes hierarchy and participation before positions exist |
| Hierarchy before position | Container tree and child ordering are resolved before RFC-004 |
| Rendering never influences layout | RFC-008 MUST NOT feed back into layout model |
| Deterministic | Same normalized document → same LLT |
| Renderer-independent | LLT contains no PDF/HTML/Canvas assumptions |
| Normalized input | Layout operates on post-normalization document (defaults applied, plugin metadata resolved) |

### 2. Layout pipeline

See [diagrams/layout-pipeline.md](./diagrams/layout-pipeline.md).

```
Document (RFC-001)
    ↓
Normalized Document (normalization layer — plugin defaults, inheritance)
    ↓
Logical Layout Model (RFC-002)  ← this RFC
    ↓
Geometry Engine (RFC-004)
    ↓
Render Tree (RFC-006)
```

| Stage | RFC-002 input | RFC-002 output |
|-------|---------------|----------------|
| **Input** | Normalized document: `pages[]`, `containers[]`, `elements[]`, `groups[]` with resolved `layout_participation` | — |
| **Output** | — | **Logical Layout Tree (LLT)** per page |

RFC-002 does **not** perform normalization, binding, constraint solving, or geometry.

---

## Data model

### 3. Container model

Each RFC-001 **container** `kind` maps to a logical formatting context.

#### 3.1 Absolute (`kind: absolute`)

| Aspect | Definition |
|--------|------------|
| **Purpose** | Region where children are positioned independently of sequential **flow** progression |
| **Ownership** | Owns `child_container_ids` and `child_element_ids` |
| **Children** | **Containers** and **elements** |
| **Ordering** | `natural` (document child list order) unless overridden by nested container rules |
| **Responsibilities** | Establish a positioning context; delegate child layout to child kind |
| **Non-responsibilities** | Sequential stacking of body content (use **flow**); page-repeat bands (use **overlay**) |
| **Lifecycle** | Created with page or parent; stable `id` |

#### 3.2 Flow (`kind: flow`)

| Aspect | Definition |
|--------|------------|
| **Purpose** | Sequential **flow** of children along a main axis (block progression) |
| **Ownership** | Owns ordered flow participants |
| **Children** | **Elements** with `layout_participation.flow` = `in_flow` or `flow_sequence`; nested **containers** that are not **overlay** |
| **Ordering** | `flow_sequence` when non-empty; else `natural` order of `child_element_ids` |
| **Responsibilities** | Define main-axis progression, gap policy reference, overflow mode |
| **Non-responsibilities** | Overlay/sticky repeat; grid/flex track sizing algorithms |
| **Lifecycle** | Typically `container_body_flow`; may nest |

#### 3.3 Overlay (`kind: overlay`)

| Aspect | Definition |
|--------|------------|
| **Purpose** | Page-scoped **overlay layer** for content that does not participate in **flow** (headers, footers, watermarks, sticky regions, security bands, annotations) |
| **Ownership** | Owns overlay-participating **elements** only |
| **Children** | **Elements** with `layout_participation.overlay.enabled` = true |
| **Ordering** | Logical sibling order among overlay **containers** under the page root; painting order deferred to RFC-006 |
| **Responsibilities** | Declare overlay scope (`page`), **overlay layer** role, repeat policy (`every_page`, `last_page` from element **behavior**) |
| **Non-responsibilities** | Flow progression; consuming flow space; numeric z-index |
| **Lifecycle** | One or more per page as sibling **overlay** **containers** under `container_root` |

**Multiple overlay containers:** A page MAY have multiple **overlay** **containers** as siblings (e.g. header overlay, watermark overlay, footer overlay). Each is a distinct logical **overlay layer**. Documents SHOULD use a conventional `container_overlay` for the common single-band case; additional overlays use descriptive IDs (e.g. `container_overlay_watermark`).

**Overlay inside overlay:** MUST NOT nest. Use sibling overlay **containers** instead.

#### 3.4 Grid (`kind: grid`)

| Aspect | Definition |
|--------|------------|
| **Purpose** | Two-dimensional cell assignment (rows × columns) |
| **Ownership** | Owns row/column track definitions (logical names) and cell assignments |
| **Children** | **Elements** assigned to cells; nested non-overlay **containers** |
| **Ordering** | Row-major or document-defined cell order (logical) |
| **Responsibilities** | Declare rows, columns, tracks, cell placement references |
| **Non-responsibilities** | Track sizing algorithms, cell measurement |
| **Lifecycle** | Optional; schema fields in document `layout` populated per RFC-002 logical schema |

**Logical concepts only:** rows, columns, tracks, cells, placement — no track size formulas.

#### 3.5 Flex (`kind: flex`)

| Aspect | Definition |
|--------|------------|
| **Purpose** | One-dimensional distribution along main axis with cross-axis alignment |
| **Ownership** | Owns flex items |
| **Children** | **Elements** as flex items; nested non-overlay **containers** |
| **Ordering** | Document order along main axis |
| **Responsibilities** | Declare main axis, cross axis, grow/shrink/basis as symbolic policies |
| **Non-responsibilities** | Flex layout algorithms, flex line breaking math |
| **Lifecycle** | Optional |

---

### 4. Flow model

**Flow** is sequential layout along a **main axis** inside a **flow** **container**.

| Concept | Definition |
|---------|------------|
| **Sequential layout** | Children processed in order; each occupies the next slot in block progression |
| **Stacking** | Logical ordering along main axis (vertical = top-to-bottom progression conceptually) |
| **Ordering** | Governed by `flow_sequence` or natural child order |
| **Gaps** | Logical space *between* siblings; owned by gap policy (§15) |
| **Intrinsic ordering** | Order derived from document structure when `flow_sequence` empty |
| **Nested flow** | **Flow** **container** inside **flow** **container** — child flow is a single block in parent |
| **Block progression** | Each flow child is one block; nested container is one block |
| **Cross-axis** | Perpendicular to main axis; alignment (§14) applies conceptually |
| **Available space** | Logical extent along main axis offered to next child (§11) |

**Flow direction** is declared in container `layout.flow_direction` (`vertical` | `horizontal`) — semantic only; axis mapping to coordinates is RFC-004.

**Elements** with `layout_participation.flow` = `none` MUST NOT be direct **flow** children in the LLT.

---

### 5. Absolute model

| Concept | Definition |
|---------|------------|
| **Absolute container** | Positioning context; children laid out independently |
| **Independent children** | Siblings do not push each other in flow sense |
| **Painting order** | Logical stack order among absolute siblings; ties to document order unless overlay |
| **Relationship to flow** | Absolute regions may sit beside or inside flow as a single block; absolute children inside do not participate in parent flow |

---

### 6. Overlay model

| Concept | Definition |
|---------|------------|
| **Headers / footers** | **Elements** in dedicated **overlay** **containers**, typically `overlay.repeat: every_page` |
| **Watermarks** | **Elements** in a separate watermark **overlay layer** **container** |
| **Sticky regions** | Logical repeat bands — `every_page` vs `last_page` from RFC-001 **behavior** |
| **Security / annotation overlays** | Additional sibling **overlay** **containers** for future document types |
| **Repeat regions** | Overlay scope across pages — pagination splits are RFC-010 |
| **Overlay stacking** | Relative logical order among sibling **overlay** **containers** and their children; numeric painting order is RFC-006 |
| **Overlay layer** | One **overlay** **container** = one logical layer (header, body band, watermark, footer, …) |
| **Relationship to page** | Each **overlay** **container** is scoped to one **page**; LLT is per-page |

Typical sibling overlay structure under page root:

```
container_root (absolute)
├── container_overlay_header (overlay)    ← overlay layer: header
├── container_overlay_watermark (overlay) ← overlay layer: watermark
├── container_body_flow (flow)
└── container_overlay_footer (overlay)    ← overlay layer: footer
```

Overlay **elements** MUST NOT participate in **flow** **containers** simultaneously (`layout_participation` mutual exclusion per RFC-001).

---

### 7. Grid model (logical)

| Concept | Definition |
|---------|------------|
| **Rows** | Named logical horizontal tracks |
| **Columns** | Named logical vertical tracks |
| **Tracks** | Row or column identifier; may be explicit or implicit |
| **Cells** | Intersection of row and column |
| **Placement** | Mapping from **element** `source_id` to `(row, column)` |

Grid **container** `layout` in RFC-001 documents MAY declare row/column names after RFC-002 Accepted. Sizing is RFC-004.

---

### 8. Flex model (logical)

| Concept | Definition |
|---------|------------|
| **Main axis** | Primary distribution direction (`horizontal` \| `vertical`) |
| **Cross axis** | Perpendicular axis |
| **Growth** | Symbolic `grow` policy on flex items (`default`, `allow`, `deny`) |
| **Shrink** | Symbolic `shrink` policy |
| **Alignment** | Main and cross alignment enums (§14) |

Flex line wrapping is a logical `wrap` flag (`nowrap` \| `wrap`); breaking rules are RFC-004.

---

### 9. Nested containers

Legal nesting matrix: [diagrams/nesting-matrix.md](./diagrams/nesting-matrix.md).

| Pattern | Verdict |
|---------|---------|
| Flow inside flow | **Allowed** — nested block |
| Flow inside absolute | **Allowed** |
| Absolute inside flow | **Allowed** — one block containing absolute context |
| Overlay inside absolute | **Allowed** — typical page root pattern |
| Overlay inside flow | **Forbidden** |
| Flow inside overlay | **Forbidden** |
| Grid inside flow | **Allowed** |
| Flex inside flow | **Allowed** |
| Overlay inside overlay | **Forbidden** — use sibling **overlay** **containers** (§3.3) |

Validation MUST emit `LAYOUT_INVALID_NESTING` on forbidden pairs (§17).

---

### 10. Child ordering

| Mode | Meaning |
|------|---------|
| **Natural order** | Order of `child_element_ids` then `child_container_ids` in document |
| **Explicit order** | Author-defined order distinct from natural |
| **Flow sequence** | Order from RFC-001 `flow_sequence` array |
| **Overlay order** | Order of overlay children for stacking semantics |
| **Painting order** | Logical sequence for overlay/absolute siblings; numeric `z_index` interpreted in RFC-004 |

Ordering is **not** geometry — it is the sequence in which RFC-004 visits nodes.

---

### 11. Available space

**Available space** is the logical region a **container** makes available to a child for layout along an axis.

| Concept | Definition |
|---------|------------|
| **Meaning** | "How much room exists along main axis for the next child" — qualitative |
| **Exposure** | **Flow** **containers** offer remaining main-axis space after prior siblings |
| **Absolute** **containers** offer their declared logical extent |
| **Overlay** **containers** offer page band extent |
| **Measurement** | RFC-004 assigns numeric sizes |

---

### 12. Intrinsic size

Symbolic sizing modes on LLT nodes (no numbers):

| Mode | Meaning |
|------|---------|
| **content** | Size driven by element content intrinsic preferences |
| **auto** | Size resolved from context (RFC-004) |
| **container** | Fill available space from parent |
| **min** / **max** / **preferred** | Hints referencing document or plugin metadata — bounds applied in RFC-004 |

**Content size** vs **container size** distinction is logical: content size is what the element "wants"; container size is what the parent offers.

---

### 13. Overflow

Overflow mode on layout nodes (enum):

| Value | Meaning |
|-------|---------|
| `visible` | Content may extend beyond logical bounds conceptually |
| `hidden` | Content clipped logically |
| `clip` | Hard clip (geometry in RFC-004) |
| `scroll` | **Reserved** — scroll containers future |
| `auto` | Resolve based on context in RFC-004 |

RFC-002 does not define clipping algorithms.

---

### 14. Alignment

Alignment enums (main and cross axis):

| Value | Meaning |
|-------|---------|
| `start` | Align to start of axis |
| `center` | Center on axis |
| `end` | Align to end of axis |
| `stretch` | Expand to fill cross-axis space |
| `space_between` | Distribute space between items |
| `space_around` | Distribute space around items |

No mathematics — RFC-004 computes positions from alignment + available space.

---

### 15. Gap model

| Concept | Definition |
|---------|------------|
| **Gap between siblings** | Logical separation along main axis in **flow** / **flex** / **grid** |
| **Gap inheritance** | Child may inherit parent gap policy unless container declares its own |
| **Gap ownership** | Declaring **container** owns gap; gaps are not **element** properties |
| **Gap policy** | `container_declared` (read from document `layout.gap` in RFC-004), `none`, `inherit` |

RFC-002 references that RFC-001 **flow** **containers** MAY declare `gap` in `layout` — interpretation is logical here, numeric in RFC-004.

---

### 16. Layout output — Logical Layout Tree (LLT)

RFC-002 **produces** the LLT. RFC-004 **consumes** it.

#### 16.1 Abstract data model

The LLT is an **abstract, immutable tree of layout nodes**. It is defined by its semantics — parent/child relationships, `source_id` references, `node_type`, `layout_role`, and container-kind-specific logical fields — not by a particular serialization.

> JSON is the **canonical interchange format** used by this specification's examples and golden tests. Implementations MAY use other internal representations (native structs, pointer graphs, persistent data structures) provided they preserve the semantics defined by this RFC and satisfy [Layout invariants](#layout-invariants).

Each layout node conceptually exposes:

| Concept | Meaning |
|---------|---------|
| `source_id` | Stable reference to RFC-001 document object |
| `node_type` | `container` or `element` (reserved kinds in §16.5) |
| Parent | Exactly one parent (except page root); implied by tree structure |
| `children` | Ordered child layout nodes |
| `layout_role` | Participation role when `node_type` is `element` |

Optional metadata (MAY appear on any node, MUST NOT be required for construction or validation):

| Field | Purpose |
|-------|---------|
| `group_ref` | RFC-001 **group** `id` — relationship metadata only; layout **groups** do not alter LLT shape |
| `layout_participation` | Copy of document participation semantics |
| `sizing_mode`, `overflow`, `gap_policy` | Symbolic layout hints (§12–§15) |

**Decision (OQ-1):** `group_ref` MUST NOT be required for constructing or validating an LLT. A **group** is metadata about element relationships; the LLT is layout structure. Pagination (RFC-010) MAY consult document **groups** independently.

#### 16.2 Canonical JSON interchange format

The specification uses JSON for examples and golden tests. Field names below are normative for interchange; internal implementations need not use these keys literally.

##### Document envelope

```json
{
  "llt_version": "1.0.0",
  "document_id": "<uuid>",
  "pages": [
    {
      "page_id": "<page_id>",
      "root": { }
    }
  ]
}
```

##### Layout node (common fields)

| Field | Required | Description |
|-------|----------|-------------|
| `node_type` | MUST | `container` \| `element` |
| `source_id` | MUST | RFC-001 object `id` |
| `container_kind` | MUST if container | `absolute`, `flow`, `overlay`, `grid`, `flex` |
| `layout_role` | MUST if element | `flow_child`, `absolute_child`, `overlay_child`, `grid_cell`, `flex_item` |
| `children` | MUST | Ordered array of child layout nodes (empty array if leaf) |
| `child_ordering` | MAY | `flow_sequence`, `natural`, `explicit` |
| `overlay_layer` | MAY | Logical layer label on **overlay** **containers** (e.g. `header`, `footer`, `watermark`) |
| `group_ref` | MAY | Optional metadata — see §16.1 |
| `layout_participation` | MAY | Copy of semantic participation from document |
| `sizing_mode` | MAY | Symbolic sizing (§12) |
| `overflow` | MAY | Overflow enum (§13) |
| `gap_policy` | MAY | Gap policy (§15) |

Container-specific fields (`flow_direction`, `grid_definition`, `flex_definition`, `overlay_scope`, `repeat_policy`) attach to container nodes only.

#### 16.3 What LLT excludes

LLT MUST NOT contain: `x`, `y`, `width`, `height`, `bounding_box`, `transform`, `rotation`, resolved styles, binding values, render hints.

#### 16.4 Determinism

Two implementations given the same normalized document MUST produce byte-identical canonical LLT JSON when serialized to the interchange format ([RFC-001 serialization rules](../RFC-001-document-schema/README.md#121-canonical-json) apply where applicable).

Examples: [examples/](./examples/) (`*.llt.json` files illustrate the interchange format only).

#### 16.5 Reserved node kinds

The following `node_type` values are **reserved** for future RFCs. They MUST NOT appear in LLT v1.0.0 output. Semantics are undefined until assigned.

| Reserved `node_type` | Intended future RFC |
|----------------------|---------------------|
| `symbol_instance` | Reusable component / symbol instantiation |
| `master_page_reference` | Master page inheritance |

Implementations MUST reject or ignore unknown `node_type` values per engine version policy.

---

### 17. Validation

Layout validation runs after RFC-001 structural validation and during LLT construction. Errors use category `layout` ([Error Model](../../phase-0/15-error-model.md)).

| Code | Severity | Condition |
|------|----------|-----------|
| `LAYOUT_INVALID_NESTING` | error | Forbidden parent/child **container** kind pair (§9, [nesting matrix](./diagrams/nesting-matrix.md)) |
| `LAYOUT_OVERLAY_IN_FLOW` | error | **Element** with `overlay.enabled` appears under a **flow** **container** in LLT |
| `LAYOUT_FLOW_IN_OVERLAY` | error | **Flow** **container** nested under **overlay** **container** |
| `LAYOUT_FLOW_CYCLE` | error | **Flow** **container** ancestry contains a cycle |
| `LAYOUT_ELEMENT_DUPLICATE` | error | Same **element** `source_id` appears more than once in LLT |
| `LAYOUT_ELEMENT_ORPHAN` | error | Document **element** missing from LLT |
| `LAYOUT_FLOW_SEQUENCE_MISMATCH` | error | `flow_sequence` references an ID not in `child_element_ids` (RFC-001 VAL-007; re-checked at layout) |
| `LAYOUT_OVERLAY_FLOW_CONFLICT` | error | Element has `overlay.enabled` and `flow` ≠ `none` (RFC-001; layout MUST NOT build) |
| `LAYOUT_CONTAINER_EMPTY` | warning | **Container** has no children and no declared purpose |
| `LAYOUT_GRID_UNPLACED_CHILD` | error | **Element** in **grid** **container** lacks cell assignment |
| `LAYOUT_FLEX_NON_ITEM` | error | Direct child of **flex** **container** is not a flex item |

**Flow cannot contain cycles:** A **flow** **container** MUST NOT be an ancestor of itself via `parent_container_id` / `child_container_ids`.

**Overlay cannot be flow participant:** **Overlay** **containers** and overlay-participating **elements** MUST NOT appear inside **flow** **containers**.

**Invalid nesting:** See §9 and [diagrams/nesting-matrix.md](./diagrams/nesting-matrix.md).

**Illegal container combinations:** **Overlay** inside **overlay** is forbidden. **Grid** and **flex** **containers** MUST NOT contain **overlay** **containers**.

Layout validation MUST NOT mutate the input document.

---

## APIs

**Not applicable.** RFC-002 is a logical specification only. Language-specific layout builder APIs are defined during implementation, not in this RFC.

---

## Algorithms

**Not applicable.** RFC-002 defines semantics, not algorithms. LLT construction algorithms are implementation details constrained by this spec and MUST be O(n) (NFR-1).

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Skip LLT; geometry reads document directly | Couples geometry to document schema; breaks layer separation |
| Merge layout + geometry in one RFC | Violates pipeline architecture ([ADR-006](../../phase-0/adr/ADR-006-layered-pipeline.md)) |
| Include numeric positions in LLT | Blurs logical vs geometric concerns; duplicates RFC-004 |
| Rename `flow_sequence` to `child_order` | Violates RFC-001 frozen terminology |

---

## Security

Layout validation limits (container depth, element count) inherit RFC-001 VAL-100–104. LLT construction MUST NOT fetch **assets** or evaluate **binding** expressions.

---

## Performance

LLT construction MUST be O(n) (NFR-1). LLT size is O(n) nodes — one per container/element in page tree.

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | Each `LAYOUT_*` validation rule (§17) |
| Golden | Normalized document → canonical LLT JSON ([examples/](./examples/)) |
| Determinism | Same input → identical LLT |
| Nesting | Illegal nesting fixtures → `LAYOUT_INVALID_NESTING` |
| Invariant | Maps to LLAY-* invariants (§ Layout invariants) |

---

## Migration

RFC-002 does not migrate documents. MyOPIP migration (RFC-001 §15) assigns **containers** such that LLT construction is deterministic. Migration tests SHOULD assert expected LLT shape for MyOPIP fixtures.

---

## Future work

- Scroll overflow containers
- Multi-page overlay continuity
- Subgrid / nested grid tracks (logical extensions)
- Constraint-aware reordering (RFC-005 interaction)
- `symbol_instance` and `master_page_reference` node semantics (§16.5)

---

## Resolved decisions

| ID | Decision |
|----|----------|
| **OQ-1** | `group_ref` MAY exist as optional metadata on LLT nodes. It MUST NOT be required for constructing or validating an LLT. |
| **OQ-2** | Multiple **overlay** **containers** per page are **allowed** as sibling overlay layers. A conventional `container_overlay` is **recommended** for the common case; the model MUST support distinct logical overlay contexts (header, footer, watermark, security, annotation, debug). Painting order belongs to RFC-006. |

---

## Examples

| File | Description |
|------|-------------|
| [simple-flow.llt.json](./examples/simple-flow.llt.json) | Single flow container, one element |
| [nested-flow.llt.json](./examples/nested-flow.llt.json) | Flow → absolute → elements |
| [overlay.llt.json](./examples/overlay.llt.json) | Multiple overlay layers + flow (prescription pattern) |
| [absolute.llt.json](./examples/absolute.llt.json) | Absolute root with absolute children |
| [grid.llt.json](./examples/grid.llt.json) | Logical grid rows/columns/cells |
| [flex.llt.json](./examples/flex.llt.json) | Logical flex row |
| [mixed-layout.llt.json](./examples/mixed-layout.llt.json) | Overlay + flow + flex + grid |

Diagrams: [diagrams/](./diagrams/).

---

## Dependencies on Other RFCs

| Relationship | RFC | Detail |
|--------------|-----|--------|
| **Consumes** | [RFC-001](../RFC-001-document-schema/) | Document Schema — `pages`, `containers`, `elements`, `groups`, `flow_sequence`, `layout_participation`, `behavior` |
| **Produces** | — | **Logical Layout Tree (LLT)** — input to RFC-004 |
| **Requires later** | [RFC-003](../RFC-003-style-model/) | Style resolution does not change LLT shape; geometry may use resolved styles |
| **Requires later** | [RFC-004](../RFC-004-geometry-engine/) | Consumes LLT; produces numeric geometry |
| **Requires later** | [RFC-005](../RFC-005-constraint-solver/) | May adjust geometry after LLT; MUST NOT replace LLT hierarchy |
| **Requires later** | [RFC-006](../RFC-006-render-tree/) | Consumes geometry output, not LLT directly |
| **Requires later** | [RFC-010](../RFC-010-pagination/) | Splits flow across pages after geometry |
| **Must not redefine** | RFC-001 | `container`, `flow_sequence`, `layout_participation`, `overlay`, `behavior`, `binding`, `extensions` |
| **Must not redefine** | RFC-003 | `style`, theme tokens |
| **Must not redefine** | RFC-004+ | Coordinates, bounding boxes, render tree |

---

## References

- [RFC-001 Document Schema](../RFC-001-document-schema/)
- [RFC Index](../README.md)
- [System Architecture Overview](../../phase-0/05-system-architecture-overview.md)
- [ADR-002 Separate layout and rendering](../../phase-0/adr/ADR-002-separate-layout-and-rendering.md)
- [ADR-006 Layered pipeline](../../phase-0/adr/ADR-006-layered-pipeline.md)
- [Performance Philosophy](../../phase-0/11-performance-philosophy.md)
