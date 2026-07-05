# System Architecture Overview

> High-level pipeline from editor to output.  
> Implementation-independent — no Django, Vue, or ReportLab assumptions in the core path.

---

## Purpose

VDE transforms a versioned **document** JSON plus **theme** and runtime **data** into rendered output (PDF, HTML, SVG, …) through a fixed sequence of layers. Each layer has a single responsibility and produces immutable output for the next.

---

## Pipeline diagram

```
┌─────────────┐
│   Editor    │  Human or API edits document JSON (via adapter)
└──────┬──────┘
       ▼
┌─────────────┐
│  Document   │  Immutable JSON: pages, elements, groups, constraints,
│   Schema    │  bindings (expressions), theme ref, schema version
└──────┬──────┘
       ▼
┌─────────────┐
│ Validation  │  → ValidationReport (errors/warnings; document unchanged)
└──────┬──────┘
       ▼
┌─────────────┐
│  Migration  │  Upgrade schema version if needed (deterministic)
└──────┬──────┘
       ▼
┌─────────────┐
│Normalization│  Defaults, inherited styles, resolved plugin metadata
└──────┬──────┘
       ▼
┌─────────────┐
│    Data     │  Resolve {{bindings}} → values, visibility, conditionals
│   Binding   │
└──────┬──────┘
       ▼
┌─────────────┐
│ Constraint  │  Resolve spatial relationships; detect cycles/conflicts
│   Solver    │
└──────┬──────┘
       ▼
┌─────────────┐
│  Geometry   │  Bounding boxes, viewports, flow regions, page breaks
│   Engine    │
└──────┬──────┘
       ▼
┌─────────────┐
│   Layout    │  → Layout Graph (resolved geometry, styles, visibility, tree)
│   Engine    │
└──────┬──────┘
       ▼
┌─────────────┐
│ Render Tree │  Immutable, renderer-independent draw list
│  Generator  │
└──────┬──────┘
       ▼
┌─────────────┐
│  Renderer   │  PDF | HTML | SVG | Canvas | … (draw only)
└──────┬──────┘
       ▼
┌─────────────┐
│   Output    │  Bytes or stream
└─────────────┘
```

---

## Layer responsibilities (summary)

| Layer | Input | Output | Must not |
|-------|--------|--------|----------|
| **Document Schema** | — | JSON model | Contain runtime data or renderer hints |
| **Validation** | Document | ValidationReport | Modify document |
| **Migration** | Document vN | Document vN+1 | Be non-deterministic |
| **Normalization** | Document | Enriched document model | Render or bind data |
| **Data Binding** | Document + data | Resolved values map | Layout or render |
| **Constraint Solver** | Document + bindings | Resolved constraints | Compute final pixels |
| **Geometry Engine** | Constraints + document | Geometry model | Import renderers |
| **Layout Engine** | Geometry + document | **Layout Graph** | Draw |
| **Render Tree Generator** | Layout Graph | **Render Tree** | Read raw document JSON in renderer |
| **Renderer** | Render Tree | Output file/stream | Compute layout |

Full definitions: [Glossary](./03-glossary.md). Principles: [Design Philosophy](./02-design-philosophy.md).

---

## Editor boundary

The **editor** (Phase 6) is not part of the core engine. It:

- Reads/writes **document** JSON through the JS public API
- Uses **plugins** for palette, property inspectors, and canvas chrome
- Sends commands to **history** (RFC-013) for undo/redo
- Calls host **adapter** preview endpoints that run the core pipeline

The editor never calls ReportLab or embed layout math duplicated from the geometry engine.

---

## Adapter boundary

**Adapters** (Phase 7) sit outside the core:

| Adapter | Responsibility |
|---------|----------------|
| Django | Theme storage, auth, preview/PDF API, image upload |
| FastAPI | Same APIs for non-Django hosts |
| Vue / React / Svelte | Editor shell, canvas UI, inspector |
| CLI | Headless validate, migrate, render |
| REST | HTTP wrapper over stable Python API |

Adapters translate host concepts (e.g. `PrescriptionTheme`) to VDE **document** + **theme** + **data**.

---

## Plugin boundary

**Plugins** extend:

- Element types (layout rules, property schema, validators)
- Renderer hooks (how a render-tree node becomes PDF/HTML primitives)
- Binding functions (domain formatters)
- Migrations (element-specific schema upgrades)

The core engine loads plugins from a registry. Unknown element types fail **validation**, not runtime crash.

---

## Intermediate representations

### Layout Graph

Canonical layout IR. Contains resolved positions, dimensions, styles, binding values, visibility, children. Still abstract — no PDF operators or HTML tags.

### Render Tree

Final IR before device drawing. Adds clip, opacity, rotation, transforms, masks. **Immutable.** All renderers for the same document share one render tree (modulo renderer capability flags).

*Rationale:* [ADR-001](./adr/ADR-001-render-tree-intermediate-representation.md), [ADR-002](./adr/ADR-002-separate-layout-and-rendering.md).

---

## Data flow example (conceptual)

1. User moves a signature block in Vue editor → updates `layout.x`, `layout.y` on element ID `sig_1`.
2. User clicks Preview → adapter POSTs document JSON + sample **data** to render API.
3. Core validates document, migrates if needed, normalizes defaults.
4. Binding resolves `{{doctor.name}}` on signature label.
5. Constraint solver places `sig_1` below flow content via `below(sig_1, flow_end)`.
6. Geometry computes **bounding box**; pagination assigns to page 1.
7. Layout engine builds **layout graph** node for `sig_1`.
8. Render tree generator emits text + image nodes.
9. ReportLab **renderer** draws PDF bytes.
10. Adapter returns PDF to browser.

Steps 3–9 run identically for production print and preview (determinism).

---

## Testing strategy (cross-phase)

Each layer accepts fixtures and returns inspectable output:

- Validation → report snapshot
- Migration → golden JSON out
- Layout → layout graph snapshot
- Render tree → tree snapshot
- Renderer → golden PDF/HTML/SVG (with tolerance policy)

See [Contributing Guide](./07-contributing-guide.md).

---

## Future capabilities (no redesign required)

Architecture supports without pipeline changes:

- Master pages, headers/footers, page numbers
- Grid/flex **containers**, auto-growing regions
- Charts, QR, barcodes (plugins)
- Multi-renderer visual diff
- Collaborative editing (command history + CRDT on document JSON)
- Caching at layout and render-tree layers

Detailed specs deferred to Phase 1 RFCs.
