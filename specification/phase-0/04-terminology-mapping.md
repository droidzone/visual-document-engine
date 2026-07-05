# Terminology Mapping

> **Bridge from MyOPIP visual builder to VDE.**  
> Source: [`docs/visual-builder-theme/`](../../visual-builder-theme/) (AI_REFERENCE, config schema, element behaviour).

Use this table when migrating code, writing RFCs, or explaining VDE to contributors familiar with the prescription builder.

---

## Core concepts

| Current MyOPIP term | VDE term | Notes |
|---------------------|----------|-------|
| `visual_layout` | **Document** layout section | `{ page_width_pt, page_height_pt, elements[], groups[] }` becomes versioned **document** JSON with `pages[]` and structured element sections |
| `document_visual_layouts` | **Document** layout collection | Map keyed by document type (`bill`, `certificate`, …) → host-app concern; VDE stores one **document** per layout; adapter selects by type |
| `PrescriptionTheme.config` | **Theme** + **Document** + host config | Split: appearance → **theme**; geometry/structure → **document**; clinical toggles → host application, not engine |
| `DoctorPrescriptionSettings.config_overrides` | Host override patch | Deep-merge over theme/document remains an **adapter** pattern; not part of core schema |
| `layout.layout_mode: "canvas"` | **Document** layout mode `visual` | Canvas-based WYSIWYG vs legacy flow-only mode; exact enum in RFC-001 |
| Element `type` string (`medicines`, `qr_verification`) | Plugin element type | Types registered via **plugin**; no hardcoded lists in core (`CANVAS_ELEMENT_TYPES`, etc.) |
| `inferIsSticky(typeId)` | Plugin default **behavior** | Sticky defaults declared in plugin metadata, not inferred by core from type name |
| `CANVAS_ELEMENT_TYPES` / type category sets | Plugin categories + layout rules | `VISUAL_CANVAS_FLOW_BODY_TYPES`, `TRAILING_POSITION_TYPES` become plugin-declared layout participation |

---

## Positioning and layout

| Current MyOPIP term | VDE term | Notes |
|---------------------|----------|-------|
| `is_sticky: true` | **Overlay** (sticky) **behavior** | Repeat at fixed **page** coordinates every page; not an element category |
| `is_sticky: false` (trailing, absolute) | **Overlay** (last page) or **flow** | Depends on constraints; maps to `footer_last` bucket today |
| `position_mode: "absolute"` | **Absolute constraint** | Canvas Y honoured for gap/placement; geometry-level concept |
| `position_mode: "relative"` | **Flow constraint** | Ignore canvas Y; place after predecessor in **flow**; margins only for gap |
| `wrap_through: true` | **Overlay** (non-flow) | Zero flow height; sticky → repeat every page, else last page |
| `x_pt`, `y_pt`, `width_pt`, `height_pt` | `layout.x`, `layout.y`, `layout.width`, `layout.height` | Structured **layout** section; units explicit in **coordinate space** |
| `margin_*_pt` | `layout.margin` or `style.spacing` | RFC-002 decides margin vs padding semantics; both supported |
| `stack_order` | `layout.z_index` | Z-order for overlapping **overlays** |
| Sticky header band / `header` partition bucket | **Overlay** + **viewport** inset | Shrinks flow **viewport** top; master page / repeating region in RFC-010 |
| `footer_repeat` partition bucket | **Overlay** (sticky) in footer region | Repeating footer **overlay** |
| `footer_last` partition bucket | **Overlay** (single page) | Last-page-only **overlay** at fixed coordinates |
| Body flow partition bucket | **Flow** child of content **container** | Body types always participate in **flow** |
| `canvas_flow_gap_before()` | **Geometry** gap rule | Absolute–absolute uses Y delta; flow-relative uses margins only |
| `sticky_content_band()` | **Viewport** / master page geometry | Computes flow frame insets from overlay positions |

---

## Document structure and ordering

| Current MyOPIP term | VDE term | Notes |
|---------------------|----------|-------|
| `document_flow` / `sections.document_flow` | **Flow sequence** | Ordered list of element IDs or types defining render order within **flow** |
| `compute_document_flow()` | Normalization: derive flow sequence | Sort by Y, insert trailing after last body; becomes explicit or computed in normalization |
| Trailing section | Footer **flow** region or footer **overlay** region | Generalized beyond prescriptions (QR, seal, signature → any footer plugin) |
| Body section | **Flow** content block | diagnosis, medicines, advice → plugin elements in main **flow** **container** |
| Header types (`clinic_logo`, `doctor_details`) | Header **overlay** or master page slots | Plugin-defined; default behavior via plugin, not type lists |
| `dont_wrap` | **Pagination** keep-together (element) | Single element must not split across pages |
| `groups[]` + `print_together: true` | **Group** with keep-together **behavior** | ReportLab `KeepTogether` → layout **pagination** rule |
| `page_footer` (element type) | Footer **overlay** element | Canvas block; distinct from semantic config below |
| `page_footer` (config section) | **Master page** / repeating **overlay** content | Address/promo on every page via onPage; maps to master page in VDE |

---

## Styling and data

| Current MyOPIP term | VDE term | Notes |
|---------------------|----------|-------|
| `colors`, `typography`, `branding` | **Theme** tokens | No positions in theme |
| `labels`, `verification_badge`, `doctor_seal` config | **Theme** + **binding** + **asset** | Seal image URL → **asset** reference; text → **binding** or theme default |
| `sections.show_*` flags | Derived visibility or **binding** conditional | Presence on canvas + host data; normalization derives visibility |
| Clinical content (medicines list, diagnosis text) | **Binding** data from host | Injected at data-binding layer; plugins declare binding schema |
| `classic` / `vibrant` engine flag | **Theme** variant or renderer style preset | Styling only; not layout partition logic |
| Preview sample data | Host **adapter** fixture | `preview_prescription_theme` sample payload → adapter test fixtures |

---

## Pipeline and files

| Current MyOPIP location | VDE layer | Notes |
|-------------------------|-----------|-------|
| `prescriptionVisualLayout.js` | JS **adapter** + editor | Schema helpers migrate to shared `vde-js`; sync logic → normalization rules |
| `visual_layout.py` partition/gaps | **Constraint solver** + **geometry** | `partition_sticky_canvas_elements()` → constraint resolution |
| `visual_canvas_assembly.py` | **Layout engine** orchestration | No ReportLab imports in VDE core equivalent |
| `visual_element_flowables.py` | ReportLab **renderer** plugin hooks | Drawing only; input is **render tree** |
| `sticky_canvas.py`, `positioned_canvas.py` | ReportLab **renderer** | Page overlay drawing from render tree nodes |
| `registry.assemble_prescription_document()` | Host **adapter** pipeline | Calls VDE: validate → migrate → bind → layout → render |
| `apply_visual_layout_to_config()` | **Normalization** + host sync | Hydrating geometry and syncing sections → normalization + adapter |

---

## Editor concepts

| Current MyOPIP term | VDE term | Notes |
|---------------------|----------|-------|
| `PrescriptionThemeVisualBuilder.vue` | **Editor** (Vue **adapter**) | Generic `vde-js` editor components wrapped for Vue |
| Layers panel | **Editor** element tree | Operates on **document** element IDs |
| Canvas drag/resize | **Editor** interaction | Emits commands (see RFC-013 History); updates `layout` |
| Live PDF preview | **Preview** via **adapter** API | Unchanged UX; backend uses VDE pipeline |
| Snapshot undo (implicit) | **Command history** (RFC-013) | Move, resize, delete, group, … with undo/redo/replay |

---

## Terms that must not carry over unchanged

| MyOPIP term | Why it changes in VDE |
|-------------|------------------------|
| "Trailing type" as a fixed category | Footer/end content is plugin-defined; "trailing" is a layout region convention, not a type enum |
| "Body type" as a fixed category | Any element can participate in **flow** via **container** membership |
| Sticky as a type default | **Behavior** on any element via plugin defaults or user override |
| Single merged `config` blob | Separated **theme**, **document**, host overrides |
| ReportLab-specific flowables in layout | **Render tree** nodes only at render boundary |

---

## Migration path summary

```
MyOPIP visual_layout (v0 implicit schema)
    → VDE migration module (RFC-001)
    → VDE document schema v1
    → Plugin mapping for each former element type
    → Golden PDF comparison against current ReportLab output
```

Detailed field-level migration belongs in RFC-001 Schema and Phase 2 Reference JSON.
