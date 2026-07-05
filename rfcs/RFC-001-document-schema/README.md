# RFC-001: Document Schema

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Author(s)** | VDE Architecture |
| **Created** | 2026-07-05 |
| **Updated** | 2026-07-05 |
| **Supersedes** | MyOPIP `visual_layout` (implicit schema v0) |
| **Superseded by** | — |
| **Phase 0 version** | 1.0 |
| **Spec version** | 1.0.0 |

> **Design specification only.** No production code, packages, or APIs are defined for implementation in this RFC.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [Glossary](../../phase-0/03-glossary.md) — not redefined here.

---

## Abstract

RFC-001 defines the canonical, versioned JSON **document** model for the Visual Document Engine (VDE). It specifies top-level structure, object hierarchy, identity rules, element sections (`layout`, `style`, `behavior`, `binding`), **coordinate space**, **container** and **group** models, **theme** references, **asset** catalog entries, **variable** declarations, serialization rules, validation requirements, and migration from MyOPIP `visual_layout`. Constraint resolution, geometry, layout algorithms, binding evaluation, plugins, and renderers are explicitly out of scope.

---

## Motivation

Every VDE pipeline stage consumes or produces document-shaped data. Without a single authoritative schema:

- RFC-002 through RFC-006 cannot define consistent inputs/outputs
- MyOPIP migration remains ambiguous
- Independent implementers would produce incompatible parsers

MyOPIP stores layout as flat `x_pt`/`y_pt` fields mixed with type-specific routing. VDE separates structure, appearance, behaviour, and data binding into explicit sections ([ADR-004](../../phase-0/adr/ADR-004-immutable-document-transformations.md), [Terminology Mapping](../../phase-0/04-terminology-mapping.md)).

This RFC is the **language specification** for VDE documents. Five independent teams implementing only this RFC MUST produce byte-identical canonical JSON for the same logical document.

---

## Goals

- Define a complete logical document model independent of Django, Vue, and ReportLab
- Satisfy [Engine Invariants](../../phase-0/10-engine-invariants.md) document, page, element, group, and theme invariants
- Enable deterministic migration from MyOPIP `visual_layout` v0
- Separate **document** from **theme** and runtime **binding** data
- Provide validation requirements testable without a renderer
- Use semver `schema_version` per [ADR-009](../../phase-0/adr/ADR-009-versioned-schema.md) and [Compatibility Policy](../../phase-0/12-compatibility-policy.md)

---

## Non-goals

This RFC MUST NOT define:

| Topic | Owner RFC |
|-------|-----------|
| Constraint solving algorithms | RFC-005 |
| Geometry computation | RFC-004 |
| Layout algorithms | RFC-002 |
| Render tree structure | RFC-006 |
| Renderer interfaces | RFC-008 |
| Binding expression language / evaluator | RFC-009 |
| Plugin registration and metadata | RFC-007 |
| Editor command history | RFC-013 |
| Font loading / shaping | RFC-012 |
| Asset fetching / caching | RFC-011 |
| Pagination algorithms | RFC-010 |

---

## Background

MyOPIP `visual_layout` shape (v0):

```json
{
  "page_width_pt": 595.28,
  "page_height_pt": 841.89,
  "document_type": "prescription",
  "elements": [ /* flat VisualElement[] */ ],
  "groups": [ /* ElementGroup[] */ ]
}
```

Elements use flat geometry (`x_pt`, `y_pt`) and behaviour flags (`is_sticky`, `position_mode`, `wrap_through`) interpreted by prescription-specific Python partition logic. VDE generalizes this into explicit sections and **container** hierarchy while preserving stable element IDs through migration.

---

## Terminology

Phase 0 glossary terms used in this RFC:

[Document](../../phase-0/03-glossary.md#document) · [Page](../../phase-0/03-glossary.md#page) · [Element](../../phase-0/03-glossary.md#element) · [Container](../../phase-0/03-glossary.md#container) · [Group](../../phase-0/03-glossary.md#group) · [Layout](../../phase-0/03-glossary.md#layout) · [Style](../../phase-0/03-glossary.md#style) · [Binding](../../phase-0/03-glossary.md#binding) · [Theme](../../phase-0/03-glossary.md#theme) · [Asset](../../phase-0/03-glossary.md#asset) · [Coordinate Space](../../phase-0/03-glossary.md#coordinate-space) · [Constraint](../../phase-0/03-glossary.md#constraint) · [Flow](../../phase-0/03-glossary.md#flow) · [Overlay](../../phase-0/03-glossary.md#overlay) · [Plugin](../../phase-0/03-glossary.md#plugin)

**Sub-terms introduced in this RFC** (schema-local; not glossary replacements):

| Term | Meaning |
|------|---------|
| `plugin_type` | String identifier matching a registered **plugin** element type |
| `flow_sequence` | Ordered list of element IDs defining **flow** order within a **container** |
| `extensions` | Plugin-owned JSON object on elements/containers; core MUST preserve unknown keys |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | A conforming document MUST include all required top-level fields in §4.1 |
| FR-2 | Every **element** MUST have `layout`, `behavior`, `binding`, and `style` objects (empty `{}` permitted) |
| FR-3 | Element `id` values MUST be unique within the document |
| FR-4 | All cross-references (`page_id`, `container_id`, `theme_ref`, `asset_id`) MUST resolve to existing objects |
| FR-5 | Documents MUST NOT embed runtime-resolved binding values, embedded themes, or renderer instructions |
| FR-6 | Unknown top-level keys MUST be preserved through round-trip serialization (forward compatibility) |
| FR-7 | `schema_version` MUST use semver `MAJOR.MINOR.PATCH` |
| FR-8 | Every **element** MUST have non-null `container_id` referencing an existing **container** |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | Validation of document structure MUST be O(n) in element + container count |
| NFR-2 | Canonical JSON serialization MUST be deterministic (§12) |
| NFR-3 | Single-page documents SHOULD remain under 2 MB JSON excluding inline asset payloads |

---

## Architecture

The document schema is the root input to the VDE pipeline ([System Architecture Overview](../../phase-0/05-system-architecture-overview.md)):

```
Document JSON (this RFC)
    → Validation (structure rules in §13)
    → Migration (if schema_version < engine target)
    → Normalization (defaults from theme/plugins — RFC-007)
    → … downstream RFCs …
```

The **editor** reads/writes document JSON. **Themes** are referenced by `theme_ref` (id or uri); embedded theme documents are defined in RFC-003, not RFC-001. Host-specific fields (e.g. MyOPIP `document_type`) MUST NOT appear in core document schema; adapters store them in `metadata.custom` if needed.

### Conceptual Node model

JSON stores `pages`, `containers`, `elements`, and `groups` as separate arrays. Conceptually, all are **Node** subtypes sharing:

| Shared property | Applies to |
|-----------------|------------|
| `id` | Page, container, element, group |
| `metadata` | Page (via page object fields), container, element, group |
| `extensions` | Container, element |

This model is not serialized as a single `nodes[]` array. It guides future APIs (RFC-015) and validation: every node has stable identity and optional plugin/adapter extensions.

**Why not unified JSON:** Flat element registry preserves MyOPIP migration and O(1) ID lookup; pages and containers remain first-class for layout hierarchy.

### Object hierarchy

```
Document
├── metadata, theme_ref, variables, assets
├── pages[]
├── containers[]          (tree via parent_container_id)
├── elements[]            (flat registry; references page + container)
└── groups[]              (cross-cutting; no layout ownership)
```

**Why flat `elements[]` registry:** Matches MyOPIP migration path; simplifies ID lookup, **group** membership, and validation. Hierarchy is expressed through `page_id`, `container_id`, and container tree — not nested JSON embedding.

**Why separate `containers[]`:** **Flow**, overlay regions, grid, and absolute regions are layout participants independent of **plugin** element types. A prescription "medicines" block is an **element** inside a **flow** **container**, not a special document region.

```mermaid
flowchart TB
    DOC[Document]
    DOC --> P1[Page page_1]
    DOC --> CROOT[Container container_root kind=absolute]
    DOC --> CFLOW[Container container_body_flow kind=flow]
    DOC --> E1[Element el_medicines]
    DOC --> E2[Element el_logo overlay]
    P1 --> CROOT
    CROOT --> CFLOW
    CFLOW --> E1
    CROOT --> E2
```

---

## Data model

### 4.1 Top-level document object

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `schema_version` | string (semver) | MUST | Document schema version. Initial standard: `"1.0.0"` |
| `document_id` | string (UUID) | MUST | Stable document identity across saves and migrations |
| `document_version` | integer ≥ 1 | MUST | Monotonic content revision (editor/history; not schema) |
| `metadata` | object | MUST | Document metadata (§4.3.1 pattern) |
| `theme_ref` | object | MUST | Theme reference (§5) |
| `variables` | object | MUST | Document-scoped variables (§8) |
| `assets` | object | MUST | Asset catalog (§10) |
| `pages` | array | MUST | Page definitions (§4.2) |
| `containers` | array | MUST | Container definitions (§4.6) |
| `elements` | array | MUST | Element registry (§4.3) |
| `groups` | array | MUST | Group definitions (§4.7) |

Empty arrays/objects are valid where marked MUST.

#### 4.1.1 Version fields — relationship

| Field | Purpose | Mutability | Example |
|-------|---------|------------|---------|
| `schema_version` | Format of JSON fields — **what the document is** | Changed only by **migration** | `"1.0.0"` |
| `document_version` | Editorial revision | Incremented on each save/edit | `42` |

**Rules:**

1. After migration, `schema_version` MUST equal the engine's target schema version for that migration path.
2. An engine MUST decide compatibility from `schema_version` alone: supported range, or **migration** required ([Compatibility Policy](../../phase-0/12-compatibility-policy.md)). The document MUST NOT declare engine compatibility fields.
3. `document_version` MUST increment by at least 1 on any user-visible document change (RFC-013 MAY define exact rules).

**Why no `minimum_supported_schema_version` / `maximum_supported_schema_version`:** Compatibility is an engine concern, not document metadata. A document describes its schema version; the engine decides whether it can read, must migrate, or must reject.

**Why separate `document_version` from `schema_version`:** Schema changes are rare and migratory; content edits are frequent. History/collaboration (RFC-013) tracks `document_version`, not schema bumps.

---

### 4.2 Page

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | MUST | Stable page ID; unique in document |
| `label` | string | MAY | Editor display name |
| `layout` | object | MUST | Page layout (§4.2.1) |
| `master_page_id` | string \| null | MUST | Reference to master page definition (RFC-010; null until then) |
| `root_container_id` | string | MUST | Entry **container** for page content |

**Purpose:** Defines physical sheet size, margins, and root **coordinate space**.

**Ownership:** Document owns pages; pages own root container reference.

**Lifecycle:** Created/deleted by editor; IDs stable across migration.

#### 4.2.1 Page layout

```json
{
  "size": { "width": 595.28, "height": 841.89 },
  "margin": { "top": 72, "right": 72, "bottom": 72, "left": 72 },
  "coordinate_space": {
    "id": "page_1_space",
    "origin": "top_left",
    "unit": "pt",
    "y_axis": "down"
  }
}
```

| Field | Description |
|-------|-------------|
| `size.width`, `size.height` | Page dimensions in `coordinate_space.unit` |
| `margin` | Inset from page edges; affects default **viewport** (RFC-004) |
| `coordinate_space` | Defines page **coordinate space** (§11) |

---

### 4.3 Element

Each object in `elements[]` represents one placed **plugin** instance.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | MUST | Stable unique ID |
| `plugin_type` | string | MUST | Registered **plugin** type identifier |
| `page_id` | string | MUST | Owning page |
| `container_id` | string | MUST | Owning **container**; MUST NOT be null |
| `metadata` | object | MUST | Editor labels and non-layout metadata |
| `layout` | object | MUST | §6 |
| `style` | object | MUST | §7 |
| `behavior` | object | MUST | §8 |
| `binding` | object | MUST | §8 (binding section) |
| `extensions` | object | MUST | Plugin-owned fields (§12.4) |

**Purpose:** Atomic content/layout participant.

**Ownership:** Belongs to exactly one **page** and exactly one **container** on that page ([Engine Invariants](../../phase-0/10-engine-invariants.md) #11). Overlay elements (headers, watermarks, page numbers) MUST live in an **overlay** **container**, never with `container_id` omitted.

**Lifecycle:** IDs MUST NOT change on migration (#13). Elements MAY be deleted; adapters SHOULD retain tombstones in history (RFC-013), not in document schema.

#### 4.3.1 Element metadata

```json
{
  "label": "Doctor signature",
  "created_at": "2026-07-05T10:00:00Z",
  "modified_at": "2026-07-05T10:00:00Z",
  "custom": {}
}
```

`metadata.custom` MAY hold adapter fields (e.g. MyOPIP `document_type`) without polluting core schema.

---

### 4.4 Layout section (element)

Replaces MyOPIP flat `x_pt`, `y_pt`, `width_pt`, `height_pt`, `margin_*_pt`, `stack_order`.

```json
{
  "position": { "x": 404, "y": 604 },
  "size": { "width": 140, "height": 36 },
  "coordinate_space": "page_1_space",
  "margin": { "top": 0, "right": 0, "bottom": 0, "left": 0 },
  "z_index": 2,
  "constraints": []
}
```

| Field | Type | Description |
|-------|------|-------------|
| `position.x`, `position.y` | number | Position in `coordinate_space`; semantics refined by RFC-002/005 |
| `size.width`, `size.height` | number \| null | null = auto-size (resolved at layout; RFC-002) |
| `coordinate_space` | string | ID referencing a defined **coordinate space** (§11) |
| `margin` | object | Outward spacing; distinct from `style.spacing` padding (RFC-003) |
| `z_index` | integer | Paint order for **overlay** elements; higher = front |
| `constraints` | array | Declarative **constraint** objects; schema in RFC-005; empty in v1.0.0 |

**Why `position` + `size` objects:** Extensible (e.g. future `anchor`, `rotation_origin`) without flat field proliferation.

**Why constraints array empty in v1.0.0:** Migration from MyOPIP populates behaviour flags; RFC-005 defines constraint object grammar. Validators MUST accept `[]` and MUST NOT require constraints in v1.0.0.

---

### 4.5 Style section (element)

Appearance only. MUST NOT contain positions or renderer-specific operators.

```json
{
  "font": {
    "family_ref": "asset_font_primary",
    "size": 11,
    "weight": 400,
    "style": "normal",
    "line_height": 1.35
  },
  "color": {
    "foreground": { "token": "text.primary", "value": null },
    "background": { "token": null, "value": null }
  },
  "border": {
    "width": 0,
    "style": "none",
    "color": { "token": "border.default", "value": null },
    "radius": 0
  },
  "background": {
    "color": { "token": null, "value": null },
    "image_ref": null
  },
  "spacing": {
    "padding": { "top": 0, "right": 0, "bottom": 0, "left": 0 }
  },
  "opacity": 1.0,
  "rotation": 0,
  "transform": {
    "scale_x": 1,
    "scale_y": 1,
    "skew_x": 0,
    "skew_y": 0
  }
}
```

| Field | Description |
|-------|-------------|
| `font.family_ref` | Reference to **asset** catalog font entry or theme token |
| `color.*.token` | Theme token name (RFC-003); `value` override when token null |
| `border`, `background`, `spacing` | Box model visuals |
| `opacity` | 0.0–1.0 |
| `rotation` | Degrees clockwise; layout box may differ from visual bounds (RFC-004) |
| `transform` | Additional transform; composed with rotation in layout (RFC-004) |

Unspecified fields MUST inherit from **theme** at normalization. Empty `style: {}` is valid.

---

### 4.6 Behavior section (element)

Behaviour is independent of **renderer**. Describes participation in layout, editor, and pagination — not how PDF/HTML draws.

```json
{
  "visibility": {
    "mode": "always",
    "binding_condition": null
  },
  "locked": false,
  "selection": {
    "selectable": true,
    "primary_group_id": null
  },
  "layout_participation": {
    "flow": "none",
    "overlay": {
      "enabled": true,
      "repeat": "every_page"
    }
  },
  "pagination": {
    "keep_together": false,
    "break_before": "auto",
    "break_after": "auto"
  },
  "interaction": {
    "lock_aspect_ratio": false,
    "resizable": true,
    "draggable": true
  }
}
```

#### 4.6.1 Visibility

| `mode` | Meaning |
|--------|---------|
| `always` | Participates in layout (subject to binding) |
| `hidden` | Excluded from layout and render |
| `conditional` | `binding_condition` expression (RFC-009) evaluated at bind time |

#### 4.6.2 Layout participation

| Field | Values | Meaning |
|-------|--------|---------|
| `flow` | `none`, `in_flow`, `flow_sequence` | Whether element participates in **container** **flow** |
| `overlay.enabled` | boolean | Element uses **overlay** positioning |
| `overlay.repeat` | `none`, `every_page`, `last_page` | **Sticky** = `every_page` ([Glossary: Sticky](../../phase-0/03-glossary.md#sticky)) |

**Mutual exclusion:** If `overlay.enabled` is true, `flow` MUST be `none`. Validators MUST emit `VALID_OVERLAY_FLOW_CONFLICT` ([Error Model](../../phase-0/15-error-model.md)).

#### 4.6.3 Pagination

| Field | Meaning |
|-------|---------|
| `keep_together` | Element (or group) MUST NOT split across pages (MyOPIP `dont_wrap`) |
| `break_before`, `break_after` | `auto`, `always`, `avoid` — semantics in RFC-010 |

#### 4.6.4 Interaction

Editor-only flags. Renderers MUST ignore `interaction`. Included so migrated MyOPIP `lock_aspect_ratio` has a home.

---

### 4.7 Binding section (element)

Schema for data attachment only. Expression **grammar** is RFC-009.

```json
{
  "content": {
    "expression": "{{patient.name}}",
    "format": null,
    "fallback": ""
  },
  "visibility": {
    "condition": null
  },
  "variables": {},
  "formatting": {
    "locale": null,
    "date_format": null,
    "number_format": null
  }
}
```

| Field | Description |
|-------|-------------|
| `content.expression` | Opaque string until RFC-009; MUST NOT be evaluated at validation |
| `content.format` | Named format plugin id or null |
| `content.fallback` | Literal used when expression resolves empty |
| `visibility.condition` | Opaque conditional expression |
| `variables` | Element-local binding variable map |
| `formatting` | Locale/format hints for binding engine |

Documents MUST NOT store resolved values (e.g. `"Dr Smith"` instead of expression).

---

### 4.8 Container

Generic layout region — not prescription-specific.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | MUST | Stable unique ID |
| `page_id` | string | MUST | Owning page |
| `parent_container_id` | string \| null | MUST | Parent container; null = direct child of page root |
| `kind` | enum | MUST | `flow`, `grid`, `overlay`, `absolute`, `flex` |
| `label` | string | MAY | Editor display |
| `layout` | object | MUST | Container-specific layout (§4.8.1) |
| `flow_sequence` | array of string | MUST | Ordered element IDs when `kind=flow` |
| `child_container_ids` | array | MUST | Nested containers |
| `child_element_ids` | array | MUST | Direct element members |
| `behavior` | object | MAY | Container-level visibility/locking |
| `extensions` | object | MUST | Plugin extensions |

#### 4.8.1 Container kinds

| Kind | Purpose | Status v1.0.0 |
|------|---------|---------------|
| `flow` | Sequential **flow** layout | Fully specified |
| `absolute` | Free positioning region | Fully specified |
| `overlay` | **Overlay** band (header/footer) | Fully specified |
| `grid` | Grid placement | **Kind reserved only** — rows, columns, tracks, gap in RFC-002 |
| `flex` | Flex placement | **Kind reserved only** — flex fields in RFC-002 |

**Why generic kinds:** Prescription "body" is a `flow` **container**, not a schema special case.

**v1.0.0 grid/flex rule:** Documents MAY set `kind` to `grid` or `flex`. The `layout` object MUST contain only `coordinate_space` (and optional `position`/`size` shell). Grid/flex-specific keys (`rows`, `columns`, `gap`, `align`, …) MUST NOT appear until RFC-002.

#### 4.8.2 Standard page container tree

Every page SHOULD use this pattern after migration:

```
container_root (absolute)
├── container_overlay (overlay)   ← headers, footers, watermarks, sticky bands
├── container_body_flow (flow)    ← sequential body content
└── … optional absolute regions
```

Every **element** MUST appear in exactly one container's `child_element_ids`. **Overlay** elements MUST use `container_overlay` (or a similarly named overlay **container** with `kind: overlay`).

#### 4.8.3 Container layout (flow example)

```json
{
  "flow_direction": "vertical",
  "gap": 12,
  "coordinate_space": "page_1_space",
  "position": { "x": 72, "y": 144 },
  "size": { "width": 451.28, "height": null }
}
```

---

### 4.9 Group

Cross-cutting collection of elements. Groups do not own layout geometry.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | MUST | Stable unique ID |
| `label` | string | MAY | Editor name |
| `element_ids` | array | MUST | Member element IDs |
| `kind` | enum | MUST | `selection`, `layout`, `reusable` |
| `behavior` | object | MUST | §4.9.1 |

#### 4.9.1 Group kinds

| Kind | Purpose |
|------|---------|
| `selection` | Editor multi-select / lock together |
| `layout` | Shared pagination (`keep_together` on group) — MyOPIP `print_together` |
| `reusable` | Future **symbol**/**component** instances (schema reserved) |

```json
{
  "pagination": { "keep_together": true },
  "locked": false
}
```

---

### 4.10 Theme reference

Themes are external to element geometry ([Engine Invariants](../../phase-0/10-engine-invariants.md) #32). RFC-001 defines **reference only** — not embedded theme documents.

```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "uri": null
}
```

| Field | Type | Description |
|-------|------|-------------|
| `id` | string (UUID) \| null | Reference to theme resource by stable id |
| `uri` | string \| null | Reference to theme resource by URI (adapter-resolved) |

**Rules:**

1. When a theme is referenced, exactly one of `id` or `uri` MUST be non-null.
2. When no theme is referenced, both MUST be null (normalization applies engine defaults).
3. Embedded inline theme objects MUST NOT appear in RFC-001 documents. RFC-003 MAY define embedded theme as a separate document type or `theme_ref` extension via ADR.

**Why not inline + id:** Dual representation forces every parser to handle two theme shapes. Reference-only keeps RFC-001 focused on document structure.

---

### 4.11 Variables (document scope)

```json
{
  "clinic_code": { "default": "MAIN", "type": "string" },
  "show_qr": { "default": true, "type": "boolean" }
}
```

| Field | Description |
|-------|-------------|
| `default` | Default when binding data absent |
| `type` | `string`, `number`, `boolean`, `object`, `array` — validation only |

Variables MAY be referenced in binding expressions (RFC-009). No computed variables in schema.

---

### 4.12 Assets (catalog)

Catalog entries only — **no URIs, no loading** (resolution is RFC-011 Asset System).

The `assets` object is keyed by `asset_id`. Each entry declares kind and opaque metadata; the Asset Manager resolves location (HTTP, filesystem, S3, database, `asset://`, memory).

```json
{
  "asset_logo": {
    "kind": "image",
    "metadata": {
      "mime_type": "image/png",
      "width_px": 200,
      "height_px": 80
    }
  },
  "asset_font_primary": {
    "kind": "font",
    "metadata": {
      "mime_type": "font/ttf",
      "family_name": "Primary"
    }
  }
}
```

| Field | Description |
|-------|-------------|
| Key | `asset_id` — stable within document; referenced by elements |
| `kind` | `image`, `font`, `icon`, `svg`, `external` |
| `metadata` | Opaque hints (dimensions, MIME, hash); MUST NOT contain fetch URLs |

Elements reference catalog keys via `style.font.family_ref`, `style.background.image_ref`, `binding` variables, or `extensions` (plugin-defined).

**Why no `uri` in document:** The core engine MUST NOT care how assets are stored. Adapters and RFC-011 map `asset_id` → bytes.

---

## Identity

### ID format

| Object | Format | Rules |
|--------|--------|-------|
| `document_id` | UUID v4 (RFC 4122) | Assigned at document creation; MUST NOT change |
| Page, element, container, group IDs | string | `^[a-zA-Z0-9_-]{1,128}$`; MUST NOT start with `$` |
| Coordinate space IDs | string | Same as above; unique within document |

**UUID vs generated IDs:** `document_id` MUST be UUID v4. If the source document already has a stored UUID, migration MUST preserve it. If absent, migration MUST generate a random UUID v4 once and persist it permanently. Deterministic hashes from content or adapter keys MUST NOT be used (duplicate copies such as "Invoice" / "Invoice Copy" MUST receive distinct IDs).

Element IDs MAY use MyOPIP legacy format (`doctor_signature_1783144056698_rbevc`) preserved through migration. New elements SHOULD use `{plugin_type}_{uuid_fragment}` or UUID.

### Uniqueness

- All `id` fields MUST be unique within their object class in one document
- `element_ids` in groups MUST reference existing elements
- `child_*_ids` in containers MUST reference existing objects

### Migration ID rules

1. Element IDs from MyOPIP MUST be copied verbatim
2. `document_id`: preserve existing UUID; else generate random UUID v4 once — never content hash
3. Generated container IDs during migration MUST use deterministic names: `container_root`, `container_body_flow`, `container_overlay`
4. ID remapping MUST NOT occur without explicit migration step recorded in migration log (adapter)

---

## Coordinate spaces (§11)

Renderer-independent coordinate model.

### 11.1 Coordinate space definition

```json
{
  "id": "page_1_space",
  "origin": "top_left",
  "unit": "pt",
  "y_axis": "down"
}
```

| Field | Values | Description |
|-------|--------|-------------|
| `origin` | `top_left` (v1.0.0 required) | Origin corner |
| `unit` | `pt`, `mm`, `px` | Length unit |
| `y_axis` | `down`, `up` | Direction of increasing Y |

**Why top-left / y-down:** Matches editor **canvas** storage; renderers transform to native space (PDF bottom-left per future ADR-012).

### 11.2 Space hierarchy

| Space | Parent | Coordinates relative to |
|-------|--------|-------------------------|
| Page space | — | Page top-left |
| Container local | Page or parent container | Container top-left |
| Element local | Owning container | Element top-left (future rich text runs) |

Transform hierarchy: page → container chain → element `layout.position` → element `style.transform` → element `style.rotation`. Composition order defined in RFC-004.

### 11.3 Nested coordinates

An element's `layout.coordinate_space` MUST reference the space in which `position` is expressed — typically the page space or a declared container local space. Container-local spaces MUST be declared in container `layout.coordinate_space` when differing from page.

---

## Serialization (§12)

### 12.1 Canonical JSON

Producers MUST serialize deterministically:

1. Object keys sorted lexicographically at every object level
2. No insignificant whitespace
3. Numbers: no `+` prefix; integers without `.0` when integral
4. Unicode UTF-8 NFC normalization for strings
5. Arrays preserve semantic order (`pages`, `flow_sequence`, `element_ids`) — NOT sorted

**Why:** Golden tests, hashing, and cross-team compatibility ([ADR-007](../../phase-0/adr/ADR-007-deterministic-rendering.md)).

### 12.2 Versioning rules

- `schema_version` updated only by migration
- Unknown top-level keys MUST be preserved on parse/serialize
- Unknown keys inside `extensions` MUST be preserved
- Unknown keys elsewhere SHOULD be rejected with `VALID_UNKNOWN_FIELD` unless in `metadata.custom`

### 12.3 Extension fields

| Location | Rule |
|----------|------|
| `metadata.custom` | Adapter-owned; core ignores |
| `extensions` on element/container | Plugin-owned; core preserves |
| Top-level unknown | Preserved for forward compatibility |

### 12.4 Plugin-owned fields

Plugins MUST NOT add fields outside `extensions` without a schema MINOR bump and RFC amendment. Validators MUST NOT reject unknown `extensions` keys for registered `plugin_type`.

---

## Validation requirements (§13)

Validation MUST NOT mutate the document ([ADR-010](../../phase-0/adr/ADR-010-validation-before-rendering.md)). Implementations MUST check:

### Structural

| Rule ID | Check |
|---------|-------|
| VAL-001 | Required top-level fields present |
| VAL-002 | Semver fields parseable |
| VAL-003 | `document_id` is valid UUID |
| VAL-004 | Unique IDs per object class |
| VAL-005 | All references resolve |
| VAL-006 | No cycles in container parent chain |
| VAL-007 | `flow_sequence` IDs ⊆ `child_element_ids` |
| VAL-008 | `overlay.enabled` ⇒ `flow` = `none` |
| VAL-009 | `plugin_type` registered (requires plugin registry — RFC-007) |
| VAL-010 | No resolved binding values detected (heuristic: no `content.value` field) |
| VAL-011 | `theme_ref`: at most one of `id`, `uri` non-null; both null allowed |
| VAL-012 | Asset catalog keys valid; no `uri` field inside asset entries |
| VAL-013 | Page `root_container_id` exists |
| VAL-014 | Each element's `page_id` matches container's `page_id` |
| VAL-015 | Every element `container_id` is non-null and references existing container |

### Limits (security)

| Rule ID | Limit |
|---------|-------|
| VAL-100 | ≤ 10,000 elements |
| VAL-101 | ≤ 1,000 containers |
| VAL-102 | ≤ 500 pages |
| VAL-103 | Nesting depth ≤ 32 containers |
| VAL-104 | JSON document ≤ 10 MB |

Violations MUST use [Error Model](../../phase-0/15-error-model.md) structure.

---

## Migration requirements (§14)

Migration engines MUST:

1. Preserve all element `id` values from source
2. Preserve semantic meaning of position, size, sticky, flow, margins
3. Be deterministic (same input bytes → same output bytes canonicalized)
4. Set `schema_version` to target version
5. Increment only `document_version` if content logically changed; otherwise preserve
6. Record source schema in `metadata.custom.migration_source` (recommended)

Migration MUST NOT drop unknown MyOPIP fields — store in `metadata.custom.legacy` or element `extensions.legacy_mypip`.

---

## MyOPIP migration (§15)

Source: MyOPIP `visual_layout` v0 ([config schema](../../../visual-builder-theme/02-config-schema.md)).

### 15.1 Top-level mapping

| MyOPIP `visual_layout` | VDE document field | Rule |
|------------------------|-------------------|------|
| *(implicit)* | `schema_version` | Set `"1.0.0"` |
| *(implicit)* | `document_id` | Preserve existing UUID; else generate random UUID v4 once |
| *(implicit)* | `document_version` | Set `1` |
| `page_width_pt` | `pages[0].layout.size.width` | First page |
| `page_height_pt` | `pages[0].layout.size.height` | First page |
| `document_type` | `metadata.custom.document_type` | Adapter field; NOT core semantics |
| `version` (frontend int) | `metadata.custom.mypip_visual_layout_version` | Legacy only |
| `elements[]` | `elements[]` | Per §15.2 |
| `groups[]` | `groups[]` | Per §15.3 |
| *(none)* | `containers[]` | Generated: `container_root`, `container_overlay`, `container_body_flow` |
| *(none)* | `theme_ref` | From parent `PrescriptionTheme.config` in adapter — `id` or `uri` only |
| `sections`, `colors`, etc. | Theme document (RFC-003) | Adapter extracts from parent config |

### 15.2 Element field mapping

| MyOPIP element field | VDE field | Rule |
|----------------------|-----------|------|
| `id` | `id` | Verbatim |
| `type` | `plugin_type` | Verbatim string |
| `label` | `metadata.label` | Verbatim |
| `x_pt` | `layout.position.x` | Round to 2 decimal places |
| `y_pt` | `layout.position.y` | Round to 2 decimal places |
| `width_pt` | `layout.size.width` | Verbatim |
| `height_pt` | `layout.size.height` | Verbatim |
| `margin_top_pt` | `layout.margin.top` | Verbatim |
| `margin_bottom_pt` | `layout.margin.bottom` | Verbatim |
| `margin_left_pt` | `layout.margin.left` | Verbatim |
| `margin_right_pt` | `layout.margin.right` | Verbatim |
| `stack_order` | `layout.z_index` | Verbatim |
| `is_sticky` | `behavior.layout_participation.overlay` | `enabled: true`, `repeat: "every_page"` if sticky |
| `is_sticky: false` + trailing absolute | `overlay.repeat` | `"last_page"` when overlay enabled (see §15.4) |
| `position_mode: "relative"` | `behavior.layout_participation.flow` | `"in_flow"`; overlay disabled |
| `position_mode: "absolute"` | `behavior.layout_participation.flow` | `"none"` |
| `wrap_through: true` | `behavior.layout_participation.overlay.enabled` | `true`; flow `none` |
| `dont_wrap` | `behavior.pagination.keep_together` | Verbatim |
| `lock_aspect_ratio` | `behavior.interaction.lock_aspect_ratio` | Verbatim |
| `canvas_auto_height` | `extensions.mypip.canvas_auto_height` | Preserve |
| `bill_table_auto_height` | `extensions.mypip.bill_table_auto_height` | Preserve |
| `seal_id` | `binding.variables.seal_id` or `extensions.mypip.seal_id` | Preserve |
| `seal_image_url` | `assets` catalog entry + `extensions.mypip.seal_asset_id` | Register `asset_id`; metadata only — adapter resolves URL (RFC-011) |

### 15.3 Group mapping

| MyOPIP group | VDE group |
|--------------|-----------|
| `id` | `id` |
| `label` | `label` |
| `element_ids` | `element_ids` |
| `print_together: true` | `kind: "layout"`, `behavior.pagination.keep_together: true` |
| *(none)* | `kind: "selection"` when `print_together` false/absent |

### 15.4 Container assignment algorithm (normative)

Migration MUST assign containers deterministically:

1. Create `page_1` from page dimensions
2. Create `container_root` (`kind: absolute`) covering full page
3. Create `container_overlay` (`kind: overlay`) as child of `container_root`
4. Create `container_body_flow` (`kind: flow`) as child of `container_root`, with margins from theme or defaults (72pt)
5. For each element, classify using MyOPIP-equivalent rules:
   - **Flow body types** (medicines, diagnosis, …) → `container_body_flow`, `flow: in_flow`
   - **`position_mode: relative`** → `container_body_flow`, append ID to `flow_sequence` in Y-order
   - **`is_sticky: true`** OR header types with sticky defaults → `container_overlay`, overlay `every_page`
   - **Non-sticky trailing absolute** → `container_overlay`, overlay `last_page`
   - **`wrap_through`** → `container_overlay`, overlay per sticky flag
6. Every element MUST appear in exactly one container's `child_element_ids`
7. `flow_sequence` order MUST match MyOPIP `compute_document_flow()` ordering
8. Container IDs MUST be: `container_root`, `container_overlay`, `container_body_flow`

### 15.5 PrescriptionTheme.config fields (adapter)

Not migrated by core `visual_layout` migrator alone:

| Config root | VDE target |
|-------------|------------|
| `colors`, `typography`, `branding` | `theme_ref.id` or `theme_ref.uri` (RFC-003 theme document) |
| `sections.document_flow` | Replaced by `flow_sequence`; MAY store in `metadata.custom.legacy_document_flow` |
| `sections.show_*` | Binding visibility / normalization (not document schema) |
| `layout.layout_mode` | `metadata.custom.layout_mode` |
| `page_footer` (config) | Master page (RFC-010) or overlay element |
| `document_visual_layouts` | One VDE document per key; adapter concern |

---

## Examples

See [`examples/`](./examples/):

| File | Description |
|------|-------------|
| [minimal-document.json](./examples/minimal-document.json) | Smallest valid document |
| [single-page-prescription.json](./examples/single-page-prescription.json) | Migrated-style prescription layout |
| [multi-page.json](./examples/multi-page.json) | Two pages, shared theme ref |
| [grouped-elements.json](./examples/grouped-elements.json) | Layout group with keep_together |
| [container-flow.json](./examples/container-flow.json) | Nested flow container |
| [theme-ref.json](./examples/theme-ref.json) | External theme reference |
| [migration-from-mypip.json](./examples/migration-from-mypip.json) | Before/after pair (commented) |

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Nested JSON elements inside containers | Harder migration; complicates group references |
| Single merged config like MyOPIP | Violates theme/layout separation invariants |
| Bottom-left Y in stored schema | Optimizes for PDF; harms editor-first UX; transform at render |
| Constraints required in v1.0.0 | Blocks migration before RFC-005; empty array accepted |
| UUID-only element IDs | Breaks MyOPIP ID stability requirement |

---

## Security

- VAL-100–104 limits mitigate billion-laughs and DoS ([RFC-014](./RFC-014-security/) future)
- Asset catalog MUST NOT contain fetch URLs; validation MUST NOT resolve assets
- `binding.content.expression` stored as opaque string; injection evaluated in RFC-009 sandbox
- `metadata.custom` MUST NOT contain credentials; adapters SHOULD strip secrets

---

## Performance

Structural validation MUST be O(n) in element + container count (NFR-1). Canonical serialization MUST be O(n log n) due to key sorting — acceptable at document sizes ≤ VAL-100.

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | Each VAL-* rule with pass/fail fixtures |
| Golden | Canonical JSON byte comparison for examples/ |
| Migration | MyOPIP fixtures → VDE → canonical JSON snapshots |
| Invariant | Maps to [Engine Invariants](../../phase-0/10-engine-invariants.md) #1–16 |
| Fuzz | Random valid trees within limits |

---

## Future work

- Master pages (`master_page_id`) — RFC-010
- Grid/flex container layout fields — RFC-002
- Constraint object schema — RFC-005
- Embedded theme documents — RFC-003
- Component/symbol instances — post RFC-007
- `reusable` group linking — post RFC-007

---

## Resolved decisions (formerly open questions)

| ID | Decision | Status |
|----|----------|--------|
| OQ-1 | Remove `minimum_supported_schema_version` and `maximum_supported_schema_version`. Keep only `schema_version`. Engine decides compatibility and migration. | **Accepted** |
| OQ-2 | Every element MUST belong to exactly one **container** (`container_id` MUST NOT be null). Use explicit `container_overlay` for overlay/sticky elements. | **Accepted** |
| OQ-3 | `document_id`: preserve existing UUID; else random UUID v4 once, persisted forever. No deterministic content hashes. | **Accepted** |
| OQ-4 | Reserve `grid` and `flex` container kinds; defer all layout semantics to RFC-002. | **Accepted** |
| OQ-5 | `theme_ref` is reference-only (`id` or `uri`). No inline embedded themes in RFC-001. | **Accepted** |
| OQ-6 | Asset catalog: `asset_id` + `kind` + `metadata` only. No URIs in document. Resolution in RFC-011. | **Accepted** |

---

## Frozen terminology (RFC-001 onward)

The following field and concept names are **frozen** with RFC-001 Accepted. RFC-002 through RFC-015 MUST use them as defined here and in [Phase 0 Glossary](../../phase-0/03-glossary.md). Renaming requires ADR approval.

| Name | Location / meaning |
|------|-------------------|
| `flow_sequence` | Ordered element IDs in a **flow** **container** |
| `layout_participation` | Element **behavior** — flow vs **overlay** participation |
| `coordinate_space` | Page/container space identifier (schema field; geometry in RFC-004) |
| `container` | Generic layout region object in `containers[]` |
| `group` | Cross-cutting element collection in `groups[]` |
| `overlay` | Container kind and overlay repeat behaviour |
| `behavior` | Element section — visibility, layout participation, pagination |
| `binding` | Element section — expressions and formatting (evaluation in RFC-009) |
| `extensions` | Plugin-owned preserved JSON on elements/containers |
| `plugin_type` | Element type identifier (registry in RFC-007) |
| `theme_ref` | `{ id, uri }` theme reference |
| `schema_version` | Document schema semver (sole compatibility field on document) |

---

## References

- [RFC Index](../README.md)
- [RFC-002 Layout Model](./RFC-002-layout-model/) *(future)*
- [RFC-003 Style Model](./RFC-003-style-model/) *(future)*
- [RFC-005 Constraint Solver](./RFC-005-constraint-solver/) *(future)*
- [ADR-009 Versioned schema](../../phase-0/adr/ADR-009-versioned-schema.md)
- [ADR-010 Validation before rendering](../../phase-0/adr/ADR-010-validation-before-rendering.md)
- [Terminology Mapping](../../phase-0/04-terminology-mapping.md)
- [Compatibility Policy](../../phase-0/12-compatibility-policy.md)
- [Error Model](../../phase-0/15-error-model.md)
- MyOPIP [02-config-schema.md](../../../visual-builder-theme/02-config-schema.md)
