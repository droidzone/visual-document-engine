# Glossary

> **Version:** Phase 0 v1.0  
> **Canonical vocabulary for VDE.**  
> Use these terms exactly as defined in all RFCs, ADRs, code comments, and user-facing documentation.

Terms are listed alphabetically. Cross-references use **bold**.

Normative language (MUST, SHOULD, …): [00-engineering-principles.md](./00-engineering-principles.md#normative-language).

---

## Vocabulary freeze

Phase 0 vocabulary is **canonical and frozen** at v1.0.

| Rule | Detail |
|------|--------|
| RFCs MUST NOT redefine terminology | Link to this glossary; use terms as defined |
| Only Phase 0 MAY modify terminology | Changes via PR to glossary + **ADR approval** |
| Synonyms MUST NOT be introduced | e.g. do not invent "Content Flow" when **Flow** is defined |
| Conflicts | [Engineering Principles — conflict resolution](./00-engineering-principles.md#conflict-resolution) |

Without this freeze, divergent terms (`Flow`, `Layout Flow`, `Document Flow`, `Section Flow`) will appear within years and break cross-RFC consistency.

---

## Anchor

A **layout** reference point on a **page** or **container** to which an element's position is attached (e.g. top-left of page, bottom of previous sibling, centre of parent). Anchoring is expressed through **constraints**, not ad hoc flags.

*Contrast:* In MyOPIP, implicit anchoring was split across `position_mode`, canvas Y, and type-based routing. VDE makes anchoring explicit in the **constraint** model.

---

## Asset

Binary or vector resource referenced by a document: images, fonts, SVG files, barcodes. Assets are identified by URI or embedded reference, resolved during normalization or at **renderer** load time. Asset metadata (dimensions, MIME type) may be cached but is not part of the immutable **document** schema's runtime data.

---

## Binding

A declarative expression that resolves document content from external **data** at render time (e.g. `{{patient.name}}`). Bindings support formatting, localization, conditionals, and computed values. The **binding engine** produces resolved values; it never performs layout or rendering.

*See also:* **Style** (appearance), **Theme** (defaults).

---

## Bounding Box

An axis-aligned rectangle `(x, y, width, height)` in a defined **coordinate space**, representing the occupied region of an element after **layout**. Used by the **geometry engine**, **layout graph**, and **render tree**. Always includes explicit units (typically points for print).

---

## Canvas

The **editor** coordinate surface on which users place and resize elements. In VDE, the canvas is an editing concept; persisted state lives in the **document** **layout** model. Canvas coordinates map to **page** space through defined transform rules.

*Note:* "Canvas" may also refer to HTML Canvas as a **renderer** target — context disambiguates.

---

## Component

A reusable, named composition of elements and **groups** with defined **layout** and **binding** slots. A **component** instance in a document references a master definition (similar to a symbol with parameters). Distinct from a **plugin** (which defines element *types*).

*Future:* Nested components, master components (Phase 1+ RFC scope).

---

## Constraint

A declarative rule expressing spatial or sizing relationship between elements (e.g. `below(A, B)`, `fill_width(A, parent)`, `align_left(A, B)`). The **constraint solver** resolves constraints into concrete **geometry**. Replaces MyOPIP's implicit `position_mode` + type routing model.

---

## Container

An element that owns a **layout** region and contains child elements. Containers define how children are arranged: **flow**, grid, flex, or absolute overlay regions. Body sections in MyOPIP (medicines, advice) become plugin-defined **containers** or leaf elements inside a flow **container**.

---

## Coordinate Space

The reference frame for positions and dimensions: origin location (top-left vs bottom-left), axis direction, and unit (pt, mm, px). Every **bounding box** and **render tree** node declares its coordinate space. Renderers transform to device space as needed.

*MyOPIP note:* Editor uses top-left origin; ReportLab uses bottom-left. VDE normalizes explicitly to avoid silent drift between renderers.

---

## Document

The top-level immutable JSON (or equivalent) representation of a printable design. Contains schema version, **pages**, **elements**, **groups**, **metadata**, **constraints**, **bindings** references, and theme reference. Must never contain runtime-resolved data or **renderer**-specific instructions.

---

## Flow

A **layout** mode where elements are placed sequentially in a region, consuming vertical (or horizontal) space and participating in **pagination**. Flow is a behaviour of a **container**, not a property of element type.

*MyOPIP mapping:* Body sections and `position_mode: relative` trailing blocks participate in flow.

---

## Geometry

Pure mathematical layout primitives: **bounding boxes**, flow regions, collision maps, margins, **anchors**, alignment, page-break candidates. Computed by the **geometry engine** without rendering or framework dependencies.

---

## Group

A first-class document object that references member elements by ID. Groups express selection, locking, **pagination** keep-together semantics, and shared transforms. Groups may nest. Distinct from a **component** (reusable template) and **container** (layout region).

*MyOPIP mapping:* `groups[]` with `print_together: true` → group with keep-together **behavior**.

---

## Layout

The structural definition of where and how elements exist: position, size, constraints, container membership, **flow** vs **overlay** participation. Stored in each element's `layout` section and document-level page settings. Does not include colours, fonts, or data values.

---

## Layout Graph

The canonical intermediate representation produced by the **layout engine**. Contains resolved **geometry**, resolved **styles**, resolved **bindings**, visibility, **constraints**, and children. Input to render-tree generation. **Renderers never read document JSON directly** — they consume the **render tree** derived from the layout graph.

---

## Master Page

A reusable **page** template defining repeating regions (headers, footers, margins, background). Document **pages** may reference a master page. Content slots are filled by document elements. Generalizes MyOPIP sticky header/footer bands and semantic `page_footer`.

---

## Overlay

A **layout** behaviour where an element is painted at fixed coordinates without consuming **flow** space (or consumes zero flow height). Includes single-page overlays and repeating (**sticky**) overlays. Expressed via **behavior** and **constraints**, not element type category.

*MyOPIP mapping:* Sticky headers, `footer_last`, `wrap_through` overlays.

---

## Page

A single sheet in a **document** with defined width, height, margins, and optional **master page** reference. Multi-page documents contain an ordered page list; **pagination** may generate additional pages dynamically from **flow** content.

---

## Pagination

The process of splitting **flow** content across multiple **pages**, applying keep-together rules, page breaks, and repeating **overlays**. Owned by the **layout engine** and **geometry engine**, not renderers.

---

## Plugin

An installable module that registers an element **type** (or renderer, binding function, migration). Declares name, icon, category, property definitions, validators, default **layout**, default **style**, layout rules, renderer hooks, and schema migrations. **No hardcoded element types in core.**

---

## Renderer

A backend that draws output from an immutable **render tree** (PDF, HTML, SVG, Canvas, etc.). Interface: `beginDocument` → `beginPage` → `renderNode` → `endPage` → `endDocument`. **Renderers never compute layout.**

---

## Render Tree

An immutable, **renderer**-independent tree derived from the **layout graph**. Nodes contain **bounding box**, opacity, rotation, clip region, resolved content, resolved **styles**, and children. Every renderer consumes the same render tree structure.

*See:* [ADR-001](./adr/ADR-001-render-tree-intermediate-representation.md).

---

## Sticky

A subtype of **overlay** behaviour: the element repeats at the same **page** coordinates on every page (e.g. letterhead, running footer). In VDE, "sticky" is not an element category — it is `behavior.overlay.repeat = true` (exact schema in RFC-002).

*MyOPIP mapping:* `is_sticky: true`.

---

## Style

Visual appearance properties for an element: typography, colours, borders, padding, opacity. Stored in element `style` or inherited from **theme**. **Style** never encodes position or data values.

---

## Symbol

A reusable graphical or structural definition placed as instances (like a stamp or logo block). Instances share definition; each instance may override **binding** or **style**. Lighter-weight than a full **component** when no parameterized slots are needed.

*Future:* Symbol library / marketplace (post Phase 8).

---

## Theme

A named collection of design tokens: fonts, colour palette, border defaults, spacing scale, icons. **Themes contain no positions.** Documents reference a theme; elements inherit unless overridden in **style**.

*MyOPIP mapping:* `colors`, `typography`, `branding` portions of `PrescriptionTheme.config`.

---

## Viewport

The visible region of a **page** or **container** available for **flow** layout after margins, **sticky** bands, and clip regions are applied. The **geometry engine** computes viewports; flow children lay out within them.

---

## Related terms (used in RFCs)

| Term | Definition |
|------|------------|
| **Element** | A single node in the document tree with `id`, plugin `type`, and `layout` / `style` / `behavior` / `binding` sections |
| **Migration** | Deterministic function upgrading document JSON from schema version N to N+1 |
| **Normalization** | Filling defaults and inherited values to produce a fully populated internal model (no rendering) |
| **Validation** | Read-only check producing a validation report; never modifies the document |
| **Adapter** | Framework-specific integration (Django, Vue) wrapping core public APIs |
