# RFC-003: Style Model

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

> **Design specification only.** No production code, pseudocode, public APIs, font loading, theme implementation, or rendering.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [RFC-001 § Frozen terminology](../RFC-001-document-schema/README.md#frozen-terminology-rfc-001-onward) and [Glossary](../../phase-0/03-glossary.md) — not redefined here.

---

## Abstract

RFC-003 defines the **logical style model** for VDE: what visual appearance *means* before any renderer interprets it. It specifies style object sections (typography, color, border, background, spacing, effects, visibility, transform), **style tokens**, inheritance and composition precedence, style catalog references, theme token interaction (reference only), validation rules, and the **Resolved Style Model (RSM)** output contract consumed by RFC-006. It is analogous to the CSS Object Model (CSSOM) — not a browser renderer.

The RSM is intentionally analogous to a **resolved type/symbol table** in a compiler: every document object receives a complete, immutable appearance description before geometry and render-tree stages enrich the pipeline.

The **document** owns hierarchy (RFC-001, LLT in RFC-002). Styles do **not** form a tree — they attach to document nodes. The RSM is a flat map keyed by `source_id`, not a hierarchical style tree.

```
LLT (hierarchy)  +  RSM (appearance)
        ↓
   Geometry (RFC-004)
        ↓
   Render Tree (RFC-006)
```

---

## Motivation

[RFC-001](../RFC-001-document-schema/) defines element `style` sections and `theme_ref` but does not define how styles combine, inherit, resolve tokens, or produce a renderer-consumable appearance model.

Without RFC-003:

- RFC-006 (Render Tree) would embed ad hoc style merging
- Theme branding would leak into geometry (RFC-004) or layout (RFC-002)
- Independent implementers would resolve the same document to incompatible appearances

RFC-001 and RFC-002 are **Accepted**. RFC-003 completes the logical document description triad: **structure** (RFC-001), **layout** (RFC-002), **appearance** (RFC-003).

---

## Goals

- Define **style** as declarative, renderer-independent logical appearance
- Specify style object sections and **style token** references
- Define inheritance, composition precedence, and merge semantics (conceptual)
- Produce a deterministic **Resolved Style Model (RSM)** from a normalized document
- Define validation rules for style structure and references
- Remain free of font loading, color management, painting, and geometry
- Preserve RFC-001 `style` section field names where they exist

---

## Non-goals

RFC-003 MUST NOT define:

| Topic | Owner |
|-------|-------|
| Font loading, embedding, OpenType, glyph shaping | RFC-012 |
| Text layout, line breaking, hyphenation | RFC-004 / RFC-010 |
| Color management, RGB/CMYK conversion | RFC-008 / renderers |
| **Theme** document schema, token catalogs, dark mode | Future Theme RFC |
| **Layout**, positions, margins in `layout` section | RFC-002, RFC-001 `layout` |
| **Geometry**, bounding boxes, transform composition math | RFC-004 |
| **Binding** evaluation, conditional visibility | RFC-009, RFC-001 `behavior.visibility` |
| Painting, PDF/HTML/SVG/Canvas output | RFC-006, RFC-008 |
| Algorithms, pseudocode, renderer APIs | Implementation phase |

Link: [Phase 0 Non-Goals](../../phase-0/08-non-goals.md).

---

## Background

MyOPIP merged typography, colours, and branding into a single `visual_layout` config with implicit theme inheritance. RFC-001 separates **document** `style` from `theme_ref`. RFC-003 specifies the logical appearance model — how element `style` objects, plugin defaults, container inheritance context, style catalog entries, and theme tokens combine into one resolved appearance per object.

See [Terminology Mapping](../../phase-0/04-terminology-mapping.md).

---

## Terminology

Phase 0 / RFC-001 terms used (not redefined):

[Style](../../phase-0/03-glossary.md#style) · [Theme](../../phase-0/03-glossary.md#theme) · [Element](../../phase-0/03-glossary.md#element) · [Container](../../phase-0/03-glossary.md#container) · [Page](../../phase-0/03-glossary.md#page) · [Document](../../phase-0/03-glossary.md#document) · [Plugin](../../phase-0/03-glossary.md#plugin) · [Asset](../../phase-0/03-glossary.md#asset)

RFC-001 frozen fields used: `style`, `theme_ref`, `behavior`, `extensions`, `plugin_type`.

**Sub-terms introduced in RFC-003** (style-layer only):

| Term | Meaning |
|------|---------|
| **Style object** | Logical appearance description attached to a document object |
| **Style value** | One property value: literal, token reference, or both (`token` + `value`) |
| **Style token** | Named symbolic reference (e.g. `PrimaryText`, `BorderMuted`) — origin undefined in RFC-003 |
| **Theme token** | Token resolved from external **theme** resource referenced by `theme_ref` — theme schema not defined here |
| **Resolved Style Model (RSM)** | Abstract output of style resolution — one resolved style per styled object |
| **Style catalog** | Named, reusable style definitions referenced by ID |
| **Style layer** | One source in the composition chain (default, theme, container, catalog, element, …) |
| **Style origin** | Metadata describing which layers contributed to a resolved node |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Style resolution MUST consume a normalized document conforming to RFC-001 |
| FR-2 | Style resolution MUST produce one RSM per document |
| FR-3 | RSM MUST include a resolved style entry for every **element** in the document |
| FR-4 | RSM MUST preserve stable `source_id` references to document objects |
| FR-5 | Resolved styles MUST NOT contain layout geometry (`position`, `size`, `bounding_box`) |
| FR-6 | Resolved styles MUST NOT contain **binding** values or runtime content |
| FR-7 | Same normalized document + same theme token provider MUST yield identical RSM (determinism) |
| FR-8 | Style resolution MUST NOT alter document identity or layout structure (LLT) |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | Style resolution MUST be O(n) in element + container count |
| NFR-2 | RSM MUST be serializable to canonical JSON interchange format for golden tests |

---

## Style invariants

These invariants MUST hold for every valid RSM. RFC-006 and renderers MAY assume them.

| ID | Invariant |
|----|-----------|
| STY-1 | Every **element** has exactly one resolved style entry in the RSM |
| STY-2 | Resolved styles are immutable once constructed |
| STY-3 | Style resolution MUST NOT change document object IDs or hierarchy |
| STY-4 | Style resolution is deterministic for a given normalized document and theme token set |
| STY-5 | Style resolution MUST NOT mutate the source document |
| STY-6 | Renderers MUST consume resolved styles from RSM (or render tree derived from RSM) — not re-merge document `style` ad hoc |
| STY-7 | Resolved styles MUST NOT contain layout geometry |
| STY-8 | Resolved styles MUST NOT contain renderer backend flags |
| STY-9 | Conditional visibility (`behavior.visibility.mode: conditional`) is evaluated in RFC-009 — RSM carries logical style regardless; visibility outcome may exclude nodes from render tree |
| STY-10 | `layout.margin` (RFC-001) and `style.spacing.padding` (RFC-003) MUST remain distinct — resolved style MUST NOT conflate them |

Link: [Engine Invariants](../../phase-0/10-engine-invariants.md).

---

## Architecture

### 1. Style philosophy

| Principle | Statement |
|-----------|-----------|
| Declarative | Style describes intended appearance; it never computes pixels |
| Immutable | Resolved styles are snapshots; changes require re-resolution |
| Renderer-independent | No PDF/HTML/Canvas-specific operators in style objects |
| No layout | Style MUST NOT encode position, size, flow, or constraints |
| No geometry | Style MUST NOT encode bounding boxes or coordinate transforms as computed values |
| No bindings | Style MUST NOT contain resolved text or data values |
| No runtime state | Style MUST NOT contain editor or session state |
| Inheritance | Unspecified properties inherit from higher-precedence layers |
| Controlled cascade | Precedence follows defined composition layers only — not arbitrary overrides |
| Precedes rendering | Style resolution completes before render-tree generation |

### 2. Style pipeline

See [diagrams/style-pipeline.md](./diagrams/style-pipeline.md).

```
Document (RFC-001)
    ↓
Normalized Document (defaults, plugin metadata)
    ↓
Style Resolution (RFC-003)  ← this RFC
    ↓
Resolved Style Model (RSM)
    ↓
    ├── (parallel) Logical Layout Tree (RFC-002) → Geometry (RFC-004)
    ↓
Render Tree (RFC-006)  ← consumes RSM + geometry
    ↓
Renderer (RFC-008)
```

| Stage | RFC-003 input | RFC-003 output |
|-------|---------------|----------------|
| **Input** | Normalized document: `elements[].style`, `theme_ref`, optional style catalog, plugin defaults | — |
| **Output** | — | **Resolved Style Model (RSM)** |

Style resolution and LLT construction (RFC-002) MAY run in parallel after normalization. Neither depends on the other. RFC-006 merges RSM with geometry output.

RFC-003 does **not** load themes, resolve fonts, or paint.

---

## Data model

### 3. Style objects

A **style object** is the logical unit of appearance. It is composed of optional sections:

| Section | Purpose |
|---------|---------|
| `typography` | Font identity and metrics — serialized as RFC-001 `style.font` |
| `text` | Text layout and writing-system semantics — `style.text` |
| `color` | Foreground and accent colours |
| `background` | Fill and background references |
| `border` | Border sides, radius, style, width, colour |
| `spacing` | Padding and inset/outset (not `layout.margin`) |
| `effects` | Opacity, reserved shadow/blur/mask/filter |
| `visibility` | Logical visible / hidden (not conditional binding) |
| `transform` | Logical scale, skew, rotation declarations (composition in RFC-004) |
| `extensions` | Plugin-owned style extensions — preserved opaque |

See [diagrams/style-object-sections.md](./diagrams/style-object-sections.md).

Style objects MUST NOT contain: `x`, `y`, `width`, `height`, `flow_sequence`, `constraints`, binding expressions, asset URIs.

### 3.1 Style values and style tokens

Every property value is a **style value** with one of these forms:

| Form | Shape | Meaning |
|------|-------|---------|
| **Literal** | `{ "value": "<literal>" }` or bare scalar in RFC-001 compatibility mode | Direct logical value (e.g. `"11pt"`, `"bold"`, `"#003366"`) |
| **Token reference** | `{ "token": "<name>" }` | Reference to a **style token** or **theme token** |
| **Token with override** | `{ "token": "<name>", "value": "<literal>" }` | Token primary; `value` used when token unresolved or as explicit override per layer rules |

**Style tokens** are first-class named symbols (e.g. `PrimaryText`, `HeadingLarge`, `BorderMuted`, `SpacingSmall`, `RadiusMedium`). A style property MAY reference a token instead of a literal.

RFC-003 establishes that the style model **can reference tokens**. It does **not** define where tokens are declared (future Theme RFC), how token catalogs are loaded, or how tokens map to literals.

**Theme tokens** are tokens resolved from the resource referenced by `theme_ref` (RFC-001). Theme document schema is out of scope. Style resolution MAY record unresolved token names in RSM metadata when theme provider is absent (test/fixture mode).

---

### 4. Typography model (logical)

**Typography** describes font identity and metrics only. In RFC-001 documents this section is serialized as `style.font`.

| Property | Document field | Values (logical) |
|----------|----------------|------------------|
| **Family** | `font.family_ref` | Asset catalog ref or token; resolved name deferred to RFC-012 |
| **Size** | `font.size` | Logical size (e.g. `"11pt"`, `"medium"`) or token |
| **Weight** | `font.weight` | `normal`, `bold`, numeric weight name, or token |
| **Stretch** | `font.stretch` | `normal`, `condensed`, `expanded`, or token |
| **Style** | `font.style` | `normal`, `italic`, `oblique`, or token |
| **Line height** | `font.line_height` | Multiplier or absolute logical size or token |

Typography MUST NOT include alignment, direction, decoration, or writing-system layout — those belong to **Text** (§4.1).

RFC-003 does **not** define font resolution, font fallback chains, or glyph metrics.

---

### 4.1 Text model (logical)

**Text** describes text layout and writing-system semantics — distinct from font identity. Serialized as `style.text` (MAY live in `extensions.text` until RFC-001 schema extension).

| Property | Field | Values (logical) |
|----------|-------|------------------|
| **Alignment** | `text.align` | `start`, `center`, `end`, `justify` — spatial effect in RFC-004 |
| **Direction** | `text.direction` | `ltr`, `rtl` — required for Arabic, Hebrew, mixed scripts |
| **Decoration** | `text.decoration` | `none`, `underline`, `line-through`, or token |
| **Transform** | `text.transform` | `none`, `uppercase`, `lowercase`, `capitalize`, or token |
| **Overflow** | `text.overflow` | `clip`, `ellipsis`, **reserved:** `visible` |
| **Whitespace** | `text.whitespace` | `normal`, `nowrap`, `pre`, **reserved:** `pre-wrap` |
| **Letter spacing** | `text.letter_spacing` | Logical spacing or token |
| **Word spacing** | `text.word_spacing` | Logical spacing or token |

Text properties support future **CJK**, **RTL**, **justification**, and **vertical text** without polluting typography. Line breaking and shaping are RFC-004 / RFC-012.

---

### 5. Color model (logical)

Logical colours — not renderer colour spaces.

| Concept | Definition |
|---------|------------|
| **Solid** | Single colour value: literal (`"#RRGGBB"`, named semantic colour) or token |
| **Gradient** | **Reserved** — `background.gradient`, `color.gradient` |
| **Pattern** | **Reserved** — repeating fill patterns |
| **Transparency** | Via `effects.opacity` or colour alpha component — logical only |
| **Inheritance** | Unspecified colour properties inherit from composition chain |

RFC-001 colour shape (frozen):

```json
{
  "foreground": { "token": "text.primary", "value": null },
  "background": { "token": null, "value": "#FFFFFF" }
}
```

RFC-003 does **not** define RGB/HSL/CMYK conversion or colour management profiles.

---

### 6. Border model (logical)

| Property | Values (logical) |
|----------|------------------|
| **Sides** | `top`, `right`, `bottom`, `left` — each MAY have independent width/style/colour |
| **Radius** | Corner radius — literal or token (`RadiusMedium`) |
| **Style** | `none`, `solid`, `dashed`, `dotted`, **reserved:** `double` |
| **Width** | `thin`, `medium`, `thick`, logical length, or token |
| **Color** | Style value (token or literal) |

RFC-001 `style.border` fields (`width`, `style`, `color`, `radius`) are preserved. Per-side borders MAY be expressed in `extensions` until schema extension via ADR.

---

### 7. Background model (logical)

| Kind | Status |
|------|--------|
| **Solid** | `background.color` — token or literal |
| **Gradient** | **Reserved** |
| **Pattern** | **Reserved** |
| **Image reference** | `background.image_ref` — asset catalog key (RFC-011 resolves); no URI |

Background MUST NOT imply layout size — geometry in RFC-004.

---

### 8. Spacing model (logical)

| Property | Meaning |
|----------|---------|
| **Padding** | `style.spacing.padding` — inward spacing (RFC-001) |
| **Margin** | Lives in `layout.margin` (RFC-001) — **not** style; STY-10 |
| **Inset** | Logical inner offset — **reserved** |
| **Outset** | Logical outer offset beyond box — **reserved** |
| **Inheritance** | Padding inherits from container resolved style unless element overrides |

Spacing values are logical lengths or tokens (`SpacingSmall`, `SpacingLarge`). No pixel computation.

---

### 9. Effects (logical)

| Effect | Status |
|--------|--------|
| **Opacity** | `opacity` or `effects.opacity` — logical `0`–`1` or token |
| **Shadow** | **Reserved** — `effects.shadow` |
| **Blur** | **Reserved** — `effects.blur` |
| **Mask** | **Reserved** — `effects.mask` |
| **Filters** | **Reserved** — `effects.filter` |

No blur algorithms or shadow rendering.

---

### 10. Visibility (logical)

| Mode | Meaning |
|------|---------|
| `visible` | Element style participates in appearance |
| `hidden` | Element styled but not painted (render tree may omit) |
| `collapsed` | **Reserved** — removes from layout and paint |

**Conditional visibility** (`behavior.visibility.mode: conditional`) belongs to RFC-009. RFC-003 resolves logical style regardless; binding evaluation determines inclusion in render tree.

Distinction: `behavior.visibility.mode: hidden` excludes from layout; `style.visibility.mode: hidden` is appearance-only.

---

### 10.1 Style capability levels

Renderers vary in supported visual features. Instead of binary support, each style property or effect declares a **capability level**:

| Level | Meaning | Renderer behaviour |
|-------|---------|-------------------|
| **required** | Core appearance | Renderer MUST support or MUST reject the document with `STYLE_CAPABILITY_REQUIRED` |
| **preferred** | Expected in full renderers | Renderer SHOULD support; MAY degrade with warning |
| **optional** | Enhancement | Renderer MAY ignore legally — no error |

Example capability assignments (normative for v1.0.0):

| Property / effect | Capability |
|-------------------|------------|
| `color.foreground`, `typography.size` | required |
| `background.color`, `border.style` | required |
| `effects.opacity` | preferred |
| `transform.rotation`, `transform.scale_x` | preferred |
| `effects.shadow` | optional |
| `effects.blur`, `effects.filter` | optional |
| `background.gradient` | optional (reserved) |

Capability metadata MAY appear on RSM entries as `capability_hints[]` for renderer negotiation (RFC-008). RFC-003 defines semantics only — not runtime capability discovery protocols.

---

### 11. Style inheritance

| Concept | Definition |
|---------|------------|
| **Inheritance** | Child objects receive unspecified style properties from ancestor context |
| **Override** | Explicit property on a lower (higher-precedence) layer replaces inherited value |
| **Default values** | Engine defaults apply when no layer specifies a property |
| **Merge rules** | Section-level merge: each property independent; object sections do not deep-merge arbitrarily across unrelated keys |
| **Precedence** | See §12 — higher layer wins for each property |

**Inheritance path (conceptual):** Page → **container** chain → **element**. **Containers** MAY contribute style to descendant **elements** when container style is declared (via future schema field or `extensions.style` convention).

No merge algorithms — only semantic rules.

---

### 12. Style composition

See [diagrams/style-composition.md](./diagrams/style-composition.md).

Composition layers (lowest to highest precedence):

| Order | Layer | Source |
|-------|-------|--------|
| 1 | Engine default | Built-in baseline |
| 2 | Theme style | Tokens from `theme_ref` resource |
| 3 | Page style | Page-level defaults if declared |
| 4 | Container style | Ancestor **container** chain |
| 5 | Plugin default | Per `plugin_type` registered defaults (RFC-007) |
| 6 | Style catalog | Named catalog entry when `style_ref` set |
| 7 | Element inline | RFC-001 `elements[].style` |

For each property, the highest layer that declares a non-null value wins. Token references are resolved against the theme token provider before the winning value is recorded in RSM (when provider available).

No calculations — precedence and merge semantics only.

---

### 13. Style identity

| Model | Definition | Implications |
|-------|------------|--------------|
| **Inline** | Properties declared directly on `elements[].style` | Highest precedence; editable per element |
| **Referenced** | Element references catalog entry via `style_ref` | Shared definition; change catalog → all references update on re-resolution |
| **Shared** | Multiple elements share same catalog ID | Deterministic identical resolved styles when overrides absent |
| **Reusable** | Catalog entries are immutable definitions at resolution time | Catalog edits require document or theme reload |
| **Immutable** | RSM entries are snapshots | Re-resolution produces new RSM; prior RSM unchanged |

RFC-003 recommends **referenced + inline override** pattern: catalog for base, element for exceptions.

---

### 14. Style catalog

A **style catalog** is a collection of named, reusable style definitions.

| Field | Required | Description |
|-------|----------|-------------|
| `catalog_id` | MUST | Stable unique ID within catalog scope |
| `label` | MAY | Human-readable name (`Heading`, `Body`, `Caption`, `Warning`) |
| `style` | MUST | Style object (partial — unspecified properties inherit at use site) |

Catalog entries MAY live in:

- External **theme** resource (not defined here)
- Document `extensions.style_catalog` (plugin convention until schema ADR)
- Future document root field

Elements reference catalog entries via `style.style_ref` or `extensions.style_ref` (convention until RFC-001 extension).

RSM MAY include `style_catalog_resolved[]` mirroring resolved catalog entries for golden tests.

---

### 15. Theme interaction

RFC-003 does **not** define **themes**.

| Relationship | Rule |
|--------------|------|
| `theme_ref` | RFC-001 reference only (`id` or `uri`) |
| Theme tokens | Style properties MAY use `{ "token": "..." }` resolved against theme |
| Theme document | Schema deferred to future Theme RFC |
| No inline themes | RFC-001 forbids embedded theme objects in documents |

```
Style property
    ↓
may reference Theme Token (by name)
    ↓
resolved by external Theme Provider (undefined here)
    ↓
recorded in RSM as literal or remaining token reference
```

Style resolution MUST NOT fetch theme resources — adapter or normalization layer supplies token maps.

---

### 16. Validation

Style validation runs during style resolution. Errors use category `style` ([Error Model](../../phase-0/15-error-model.md)).

| Code | Severity | Condition |
|------|----------|-----------|
| `STYLE_UNKNOWN_PROPERTY` | error | Property key not in schema or registered plugin extension |
| `STYLE_INVALID_VALUE` | error | Value shape invalid for property (e.g. opacity out of logical range) |
| `STYLE_INVALID_INHERITANCE` | error | Illegal inheritance override (e.g. padding on non-box element type) |
| `STYLE_CIRCULAR_CATALOG_REF` | error | Style catalog entry references itself directly or indirectly |
| `STYLE_DUPLICATE_CATALOG_ID` | error | Two catalog entries share same `catalog_id` |
| `STYLE_UNKNOWN_CATALOG_REF` | error | `style_ref` points to missing catalog entry |
| `STYLE_UNKNOWN_TOKEN` | warning | Token name not in theme provider map (may proceed with `value` fallback) |
| `STYLE_ILLEGAL_OVERRIDE` | error | Override violates plugin validator rules (RFC-007) |
| `STYLE_CONFLICTING_LAYERS` | warning | Two same-precedence layers both claim property (implementation SHOULD pick higher layer) |
| `STYLE_CAPABILITY_REQUIRED` | error | Renderer declares missing support for a **required** capability (RFC-008 negotiation) |
| `STYLE_ELEMENT_MISSING` | error | Document **element** has no RSM entry after resolution |

Validation MUST NOT mutate the source document.

---

## Resolved Style Model contract

RFC-003 **produces** the RSM. RFC-006 **consumes** it (with geometry from RFC-004).

### Abstract data model

The RSM is an **abstract, immutable map** from document object `source_id` to fully composed **style objects**. It is **not** a tree — the document hierarchy lives in the LLT (RFC-002).

> JSON is the **canonical interchange format** for examples and golden tests. Implementations MAY use other internal representations provided they preserve semantics and satisfy [Style invariants](#style-invariants).

Each RSM entry conceptually exposes:

| Concept | Meaning |
|---------|---------|
| `source_id` | RFC-001 object `id` |
| `source_kind` | `element`, `container`, or `page` |
| `resolved_style` | Complete composed style object |
| `style_origin` | Optional metadata — layers and catalog refs applied |

### Canonical JSON interchange format

```json
{
  "rsm_version": "1.0.0",
  "document_id": "<uuid>",
  "theme_ref": { "id": "<uuid>", "uri": null },
  "style_catalog_resolved": [],
  "entries": {}
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `rsm_version` | MUST | RSM schema semver |
| `document_id` | MUST | From source document |
| `theme_ref` | MAY | Copy of document theme reference |
| `style_catalog_resolved` | MAY | Resolved catalog entries for debugging/golden tests |
| `entries` | MUST | Map of `source_id` → resolved style entry |

**Interchange note:** Examples use `entries` as an array of objects for readability. Canonical form MAY use an object map keyed by `source_id`; both MUST be semantically equivalent.

| Entry field | Required | Description |
|-------------|----------|-------------|
| `source_id` | MUST | Document object ID |
| `source_kind` | MUST | `element` \| `container` \| `page` |
| `resolved_style` | MUST | Composed style object |
| `style_origin` | MAY | Layer trace metadata |
| `unresolved_tokens` | MAY | Token names not resolved (fixture mode) |
| `capability_hints` | MAY | Capability level hints (§10.1) |

### What RSM excludes

RSM MUST NOT contain: layout geometry, binding values, render hints, font file bytes, resolved asset URIs, PDF operators.

### Determinism

Same normalized document + same theme token map MUST produce byte-identical canonical RSM JSON.

Examples: [examples/](./examples/) (`*.rsm.json` illustrate interchange format only).

---

## Reserved future features

The following MUST NOT appear in RSM v1.0.0 output. Semantics reserved for future RFCs.

| Feature | Reserved field / concept |
|---------|--------------------------|
| Animations | `effects.animation`, `transitions` |
| Transitions | `effects.transition` |
| Dark mode | `theme_variant`, `color_scheme` |
| Responsive themes | `breakpoints`, `media` |
| Accessibility themes | `a11y.contrast`, `forced_colors` |
| Variable fonts | `font.variation_settings` |
| Named palettes | `palette_ref` |
| **Print profile** | `print_profile` — see § below |

### Print profile (reserved)

VDE is primarily a print engine. The following namespace is **reserved** — no semantics in v1.0.0:

```
print_profile
├── draft
├── high_quality
├── grayscale
├── photo
├── archival
└── press
```

Print profile MAY affect colour intent, resolution hints, and renderer output mode in a future RFC. RFC-003 records only that the namespace exists.

Implementations MUST reject or ignore unknown top-level style keys per version policy.

---

## APIs

**Not applicable.** RFC-003 is a logical specification only.

---

## Algorithms

**Not applicable.** RFC-003 defines semantics, not algorithms. Style resolution MUST be O(n) (NFR-1).

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Embed style merging in RFC-006 | Couples render tree to document schema; breaks layer separation |
| Resolve styles during geometry | Blurs appearance vs spatial concerns |
| Inline-only styles (no catalog/tokens) | Prevents theming, white-label, and accessibility variants |
| Define theme schema in RFC-003 | Scope creep; theme is separate resource model |
| Conflate `layout.margin` and `style.spacing.padding` | Violates RFC-001 separation; breaks layout/style independence |
| Name output "Resolved Style Tree" | Styles do not form a hierarchy; document does. **RSM** is a map keyed by `source_id` |

---

## Security

Style validation inherits RFC-001 document size limits. Style resolution MUST NOT evaluate **binding** expressions or fetch remote theme URIs without adapter sandbox (RFC-014). Token maps supplied by adapter MUST be treated as untrusted input — validate keys and value shapes.

---

## Performance

Style resolution MUST be O(n) (NFR-1). RSM size is O(n) entries — one per **element** minimum; **container** and **page** entries optional (see Resolved decisions).

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | Each `STYLE_*` validation rule (§16) |
| Golden | Normalized document → canonical RSM JSON ([examples/](./examples/)) |
| Determinism | Same input + token map → identical RSM |
| Invariant | STY-* invariants |
| Composition | Layer precedence fixtures |
| Token | Unresolved token → warning + fallback behaviour |

---

## Migration

MyOPIP `colors`, `typography`, and `branding` map to `theme_ref` (RFC-001 §15). Element-level MyOPIP visual properties map to RFC-001 `style` sections; RFC-003 defines how they resolve. Migration tests SHOULD assert expected RSM shape for MyOPIP fixtures.

---

## Future work

- Theme document RFC (token catalog schema)
- Per-side border schema in RFC-001
- Document root `style_catalog[]` field (ADR)
- Container `style` section in RFC-001
- Gradient, pattern, shadow semantics
- `collapsed` visibility interaction with layout

---

## Resolved decisions

| ID | Decision |
|----|----------|
| **OQ-1** | `style_catalog` remains deferred — use `extensions.style_catalog` or external theme until Theme RFC or ADR adds document root field. |
| **OQ-2** | RSM MUST include every **element** (STY-1). **Container** and **page** entries are **optional** — included only when they contribute style or for inheritance debugging. |
| **Arch-1** | Output renamed from "Resolved Style Tree" to **Resolved Style Model (RSM)** — styles attach to document nodes; hierarchy is LLT. |
| **Arch-2** | **Typography** (`style.font`) and **Text** (`style.text`) are distinct logical sections. |
| **Arch-3** | **`print_profile`** namespace reserved for print engine (draft, high_quality, grayscale, photo, archival, press). |
| **Arch-4** | **Style capability levels** (`required`, `preferred`, `optional`) defined for renderer negotiation. |

---

## Examples

| File | Description |
|------|-------------|
| [minimal-style.rsm.json](./examples/minimal-style.rsm.json) | Single element, minimal resolved style |
| [shared-style.rsm.json](./examples/shared-style.rsm.json) | Two elements sharing catalog style |
| [inherited-style.rsm.json](./examples/inherited-style.rsm.json) | Container → element inheritance |
| [catalog-style.rsm.json](./examples/catalog-style.rsm.json) | Heading, Body, Warning catalog entries |
| [container-style.rsm.json](./examples/container-style.rsm.json) | Container padding/border inherited by child |
| [element-override.rsm.json](./examples/element-override.rsm.json) | Catalog base + element colour override |
| [theme-token-reference.rsm.json](./examples/theme-token-reference.rsm.json) | Properties referencing theme/style tokens |

Diagrams: [diagrams/](./diagrams/).

---

## Dependencies on Other RFCs

| Relationship | RFC | Detail |
|--------------|-----|--------|
| **Consumes** | [RFC-001](../RFC-001-document-schema/) | Document Schema — `elements[].style`, `theme_ref`, `behavior`, `extensions`, `plugin_type` |
| **Produces** | — | **Resolved Style Model (RSM)** — input to RFC-006 |
| **Parallel** | [RFC-002](../RFC-002-layout-model/) | LLT construction independent of style; neither mutates the other |
| **Deferred** | [RFC-004](../RFC-004-geometry-engine/) | Transform composition; text alignment spatial effect |
| **Deferred** | [RFC-006](../RFC-006-render-tree/) | Merges RSM + geometry into draw tree |
| **Deferred** | [RFC-007](../RFC-007-plugin-system/) | Plugin default styles and style validators |
| **Deferred** | [RFC-009](../RFC-009-data-binding/) | Conditional visibility evaluation |
| **Deferred** | [RFC-011](../RFC-011-asset-system/) | `family_ref`, `image_ref` resolution |
| **Deferred** | [RFC-012](../RFC-012-font-system/) | Font loading, metrics, shaping |
| **Deferred** | Future Theme RFC | Theme document schema, token catalogs, dark mode |
| **Must not redefine** | RFC-001 | `style`, `theme_ref`, `layout`, `behavior`, `binding`, `extensions` |
| **Must not redefine** | RFC-002 | Layout structure, LLT, `flow_sequence`, `layout_participation` |
| **Must not redefine** | RFC-004+ | Geometry, bounding boxes, render tree paint |

---

## References

- [RFC-001 Document Schema](../RFC-001-document-schema/)
- [RFC-002 Layout Model](../RFC-002-layout-model/)
- [RFC Index](../README.md)
- [System Architecture Overview](../../phase-0/05-system-architecture-overview.md)
- [ADR-002 Separate layout and rendering](../../phase-0/adr/ADR-002-separate-layout-and-rendering.md)
- [ADR-006 Layered pipeline](../../phase-0/adr/ADR-006-layered-pipeline.md)
- [Error Model](../../phase-0/15-error-model.md)
- MyOPIP [02-config-schema.md](../../../visual-builder-theme/02-config-schema.md)
