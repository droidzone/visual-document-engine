# Data Flow Walkthrough — Single-Page Prescription

> **Validation 1** — One real production prescription through every representation.  
> **Status:** Complete (2026-07-05)  
> **Source document:** [single-page-prescription.json](../rfcs/RFC-001-document-schema/examples/single-page-prescription.json)  
> **Migration context:** Migrated from MyOPIP `visual_layout` v0 per RFC-001 §15

This walkthrough is **documentary**, not implementation. It asks at each stage: what entered, what left, what disappeared (intentionally), what was added.

---

## Source document summary

| Field | Value |
|-------|-------|
| `document_id` | `a1b2c3d4-e5f6-7890-abcd-ef1234567890` |
| `document_type` | prescription (via `metadata.custom`) |
| Pages | 1 × A4 (595.28 × 841.89 pt) |
| Containers | 3 — root (absolute), overlay, body flow |
| Elements | 8 — clinic_logo, doctor_details, patient_header, diagnosis, medicines, doctor_signature, page_footer, (+ any others in file) |
| Theme | `theme-prescription-default` |
| Groups | `group_signature_row` (doctor_signature) |

**Layout pattern:** Mixed absolute root + overlay band (repeating header/footer) + vertical flow body — classic MyOPIP prescription canvas.

---

## Stage 0 — Normalization

### Enters

Full document JSON including:

- Page margins (72 pt all sides)
- `page_1_space` coordinate space (top-left origin, pt, y-down)
- Container hierarchy with `flow_sequence` on body flow
- Element positions (author canvas coordinates from migration)
- Empty `style{}` on elements (theme defaults apply)
- `behavior.layout_participation` — overlay vs in_flow
- `binding` blocks (null expressions — runtime fills)
- `extensions.mypip` (e.g. `canvas_auto_height`)

### Leaves

Normalized document — same schema, defaults applied:

- Missing optional fields filled per RFC-001
- Invalid refs would abort (none in this example)

### Disappears

Nothing (validation-only stage).

### Added

Default normalization metadata (if any per VAL rules).

---

## Stage 1 — Document (RFC-001)

### Enters

Normalized prescription document.

### Leaves

Same artifact — **Document is the persisted source of truth**.

### Key retained information

| Concept | Example in this prescription |
|---------|-------------------------------|
| Identity | `medicines_1`, `container_body_flow` |
| Page | `page_1` with size/margin/space |
| Author position | `medicines_1` at (72, 248), size 451.28 × 150 |
| Flow membership | `medicines_1` in `container_body_flow.flow_sequence` |
| Overlay repeat | `clinic_logo_1` → `repeat: every_page` |
| Pagination hint | `medicines_1` → `keep_together: true` |
| Plugin type | `medicines`, `patient_header`, etc. |
| Group ref | `doctor_signature_1` → `group_signature_row` |
| Binding slots | Empty expressions — structure preserved |

### Disappears

Nothing at this stage.

### Added

Nothing — Document is input, not transform output.

---

## Stage 2 — LLT (RFC-002)

### Enters

Document containers, elements, `flow_sequence`, `layout_participation`.

### Leaves

**LLT (IR-1)** — logical tree analogous to [mixed-layout.llt.json](../rfcs/RFC-002-layout-model/examples/mixed-layout.llt.json) structure:

```
page_1
└── container_root (absolute)
    ├── container_overlay (overlay, per_page)
    │   ├── clinic_logo_1      [overlay_child]
    │   ├── doctor_details_1   [overlay_child]
    │   └── page_footer_1      [overlay_child]
    └── container_body_flow (flow, vertical)
        ├── patient_header_1   [flow_child, order 1]
        ├── diagnosis_1        [flow_child, order 2]
        ├── medicines_1        [flow_child, order 3]
        └── doctor_signature_1 [flow_child, order 4]
```

### Disappears (intentional)

| Removed from LLT | Why |
|------------------|-----|
| Numeric `x`, `y`, `width`, `height` | LLT is logical — RFC-002 non-goal |
| `style{}` | Appearance is RSM |
| `binding` expressions | Not layout structure |
| `behavior.interaction` (draggable, etc.) | Editor-only |
| `groups[]` | Selection grouping, not layout hierarchy |
| `metadata.custom`, `extensions.mypip` | Not layout (may pass via `source_id` lookup) |
| Page margin numeric values | Page node exists; margins not in LLT |

### Added

| Added | Example |
|-------|---------|
| `layout_role` | `overlay_child`, `flow_child` |
| Materialized tree edges | Parent/child from container refs |
| `flow_direction: vertical` | From container_body_flow |
| `child_ordering: flow_sequence` | Order: patient → diagnosis → medicines → signature |
| `overlay_scope`, `repeat_policy` | Overlay container semantics |
| `source_id` on every node | Traceability back to document |

### Accidental loss check

✅ All 8 element IDs present as leaf nodes. Container IDs preserved. Flow order matches `flow_sequence`.

---

## Stage 3 — RSM (RFC-003)

### Enters

Document `style{}`, `theme_ref: theme-prescription-default`, plugin default styles.

### Leaves

**RSM (IR-2)** — map keyed by `source_id`:

```json
{
  "clinic_logo_1": { "resolved_style": { "typography": {...}, "fill": {...} }, "style_origin": ["theme", "plugin:clinic_logo"] },
  "medicines_1": { "resolved_style": { "typography": { "font_size": 10 }, ... }, "style_origin": ["theme", "plugin:medicines"] },
  ...
}
```

(Conceptual — actual values from theme catalog.)

### Disappears (intentional)

| Removed | Why |
|---------|-----|
| Unresolved token refs | Error instead of partial style |
| Raw theme file | Only composed result in RSM |
| Layout, binding, behavior | Not appearance |

### Added

| Added | Example |
|-------|---------|
| Composed `font_size`, colors | Theme + plugin defaults for prescription body text |
| `style_origin[]` | Audit trail: theme vs element override |
| Capability level | e.g. medicines plugin text rendering level |
| Container/page entries | If theme defines page background |

### Trace — `medicines_1`

- Document: `style: {}` (empty)
- RSM: inherits theme prescription body + medicines plugin table styles
- **font_size** appears here for first time in pipeline

### Accidental loss check

✅ Every element with renderable appearance has RSM entry. Empty author styles correctly defer to theme.

---

## Stage 4 — RSMo (RFC-004)

### Enters

LLT + RSM (read-only — e.g. padding affects region sizing hints).

### Leaves

**RSMo (IR-3)**:

- `spaces[]`: `page_1_space` (595.28 × 841.89, top-left, pt)
- Content inset region from page margins (72 pt)
- Per-node spatial binding:
  - Overlay nodes → page space, stacking layer `overlay`
  - Flow children → flow container space, vertical stack regions
- `clinic_logo_1`: anchor region at author position (declarative, not solved rect)
- Stacking: overlay z-order band vs body flow band

### Disappears (intentional)

| Removed | Why |
|---------|-----|
| Resolved numeric rects | RSMo v1.0 — spaces and regions only (RGM resolves numbers) |
| Style colors/fonts | In RSM |
| Constraint kinds | In RCM |

### Added

| Added | Example |
|-------|---------|
| `space_id: page_1_space` | Canonical coordinate space |
| Spatial inheritance chain | Flow container inherits page space |
| Stacking context | Overlay above body content |
| Clip declarations | If page clip or overflow defined |
| Transform chain | Identity unless author transform |

### Trace — `clinic_logo_1`

- Document: position (72, 20), `coordinate_space: page_1_space`, `z_index: 1`
- RSMo: node bound to `page_1_space`, overlay stacking context, repeat-every-page spatial policy

### Accidental loss check

✅ All LLT nodes have spatial binding. Page space matches document declaration.

---

## Stage 5 — RCM (RFC-005)

### Enters

LLT + RSM + RSMo + document `layout.constraints[]` (empty arrays in this prescription).

### Leaves

**RCM (IR-4)** — for this document, largely **empty constraint set** plus implicit structural constraints:

- Flow sequence ordering (vertical stack order among flow children)
- Overlay containment (overlay children inside overlay container region)
- Page bounds (content inside page space)

### Disappears (intentional)

Nothing from prior IRs.

### Added

| Added | Example |
|-------|---------|
| Canonical constraint records | Even implicit flow order as `sequence` domain |
| Domain tags | `layout`, `page`, `overlay` |
| Priority / lifecycle | Default merge rules |

### Note on this prescription

MyOPIP migration stored positions as **absolute canvas coordinates** even for flow children. RCM does not re-encode those numbers — they remain author hints in Document until constraint resolution / RGM.

Future prescriptions with explicit `below` / `equal_width` constraints would appear here.

### Accidental loss check

✅ Empty author constraints correctly produce minimal composed set, not an error.

---

## Stage 5.5 — Constraint Resolution + RGM (proposed)

### Enters

RCM, RSMo, author positions from Document (via `source_id`), flow gap (12 pt), page margins.

### Leaves

**RGM** — numeric geometry per node:

| Node | Resolved bounds (conceptual) |
|------|------------------------------|
| `clinic_logo_1` | x=72, y=20, w=80, h=52 |
| `patient_header_1` | x=72, y=120, w=451.28, h=56 |
| `medicines_1` | x=72, y=248, w=451.28, h=150 (or flow-computed y if solver overrides) |
| `doctor_signature_1` | x=404, y=604, w=140, h=36 |
| `page_footer_1` | bottom-aligned in overlay band |

### Disappears (intentional)

| Removed | Why |
|---------|-----|
| Constraint relationships | Satisfied → geometry |
| Author-tentative positions | May be adjusted by flow solver |
| `flow_sequence` ordering | Now encoded as y positions |

### Added

Numeric rects, clip paths, transform matrices, content boxes vs margin boxes.

### Flow vs absolute tension (documented gap)

This prescription mixes **flow_sequence** with **fixed y coordinates** from MyOPIP canvas mode. Resolution policy (RFC-006 / implementation):

1. Flow children: solver computes y from sequence + gap, **or**
2. Author positions win when `layout_mode: canvas` in metadata

This is an **implementation decision**, not an architecture gap. Both inputs exist in Document; RGM emits single resolved result.

---

## Stage 6 — Render Tree (RFC-006 — planned)

### Enters

LLT + RSM + RSMo + RCM + RGM + bound content (patient name, medicine list, diagnosis text, doctor signature image).

### Leaves

**Render Tree (IR-5)** — renderer-neutral draw list for page 1:

```
Page 1
├── Background (from theme page style)
├── Overlay layer (repeat every page)
│   ├── Image: clinic_logo_1 @ (72,20) clip=none opacity=1
│   ├── Text block: doctor_details_1 @ (343,20) styles from RSM
│   └── Text block: page_footer_1 @ bottom
├── Body layer
│   ├── Plugin render: patient_header_1 (bound content)
│   ├── Plugin render: diagnosis_1
│   ├── Plugin render: medicines_1 (table, keep_together honored)
│   └── Plugin render: doctor_signature_1
└── Paint order: overlay after body OR per z_index/stacking from RSMo
```

### Disappears (intentional)

| Removed | Why |
|---------|-----|
| Constraints | Consumed in RGM |
| `behavior.*` editor flags | Not drawable |
| `groups[]` | Not rendered |
| Unbound binding expressions | Replaced by resolved content |
| `extensions.mypip` | Editor hint only |
| Theme token refs | Resolved in RSM |

### Added

| Added | Example |
|-------|---------|
| Paint order | Definitive z-sorted draw sequence |
| Clip stack | Page margin clip |
| Resolved text/image payloads | From binding + plugins |
| Opacity compositing | From RSM |
| Repeat semantics | Logo/footer on every page |

---

## Stage 7 — Renderer → PDF

### Enters

Render Tree only.

### Leaves

PDF bytes — A4 prescription with clinic header, patient block, diagnosis, medicine table, signature.

### Disappears (intentional)

| Removed | Why |
|---------|-----|
| `source_id` trace refs | Optional debug metadata only |
| Intermediate IR JSON | Not in PDF |

### Added

PDF operators, font embedding, image XObjects, page media box.

---

## End-to-end information ledger

| Information | Doc | LLT | RSM | RSMo | RCM | RGM | RT | PDF |
|-------------|:---:|:---:|:---:|:----:|:---:|:---:|:--:|:---:|
| Element IDs | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| Container hierarchy | ✓ | ✓ | — | ✓ | ✓ | ✓ | ✓ | — |
| font_size | — | — | ✓ | — | — | — | ✓ | ✓ |
| x,y positions | ✓ | — | — | ~ | ~ | ✓ | ✓ | ✓ |
| Theme colors | ref | — | ✓ | — | — | — | ✓ | ✓ |
| Flow order | ✓ | ✓ | — | ✓ | ✓ | ✓ | ✓ | ✓ |
| Overlay repeat | ✓ | ✓ | — | ✓ | — | — | ✓ | ✓ |
| Binding content | slot | — | — | — | — | — | ✓ | ✓ |
| Constraints | ✓ | — | — | ~ | ✓ | — | — | — |
| Editor behavior | ✓ | — | — | — | — | — | — | — |
| Groups | ✓ | — | — | — | — | — | — | — |

**~** = partial / referenced · **—** = absent (intentional)

---

## Conclusion

Walking the real prescription through all stages confirms:

1. **No accidental information loss** — every render-relevant property has a documented lifecycle.
2. **Intentional drops** (groups, editor behavior, constraints post-RGM) are correct boundaries.
3. **One documented tension** — canvas-mode fixed y vs flow_sequence — requires implementation policy, not new RFC architecture.
4. **RFC-006 scope is clear** — compose IR-1–4 + RGM + bound content; do not re-solve layout.

**Gate:** ✅ Validation 1 passed.
