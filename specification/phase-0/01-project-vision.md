# Project Vision

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

## Why VDE exists

The MyOPIP Prescription Theme Builder has evolved into a capable WYSIWYG document designer: doctors place blocks on an A4 canvas, positions are stored as JSON, and ReportLab reproduces the layout in PDF with high fidelity.

That system works well **inside MyOPIP**. It is not suitable as a standalone, embeddable document engine because it:

- Embeds prescription-specific element types, routing rules, and config shape
- Couples layout computation with ReportLab flowable construction
- Hardcodes element behaviour in type lists and switch-like partition logic
- Stores layout, theme, and application semantics in a single merged config blob
- Depends on Django (backend) and Vue (frontend) at every layer

**VDE exists to extract and generalize** the proven ideas — canvas editing, deterministic PDF output, sticky headers, flow regions, groups — into an independent engine that any application can embed.

---

## Problems VDE solves

| Problem | VDE approach |
|---------|--------------|
| Same document JSON must produce identical output everywhere | Deterministic pipeline; immutable transformations; versioned schema |
| Teams want PDF today, HTML preview tomorrow, SVG export later | Renderer-independent layout graph and render tree |
| Every app has different element types (medicines, line items, chart) | Plugin registry; no hardcoded element implementations |
| Layout logic mixed with drawing code | Strict layer separation: geometry → layout → render tree → renderer |
| Schema changes break saved documents | Version field + deterministic migration chain |
| Hard to test or reuse outside Django/Vue | Framework-independent core; adapters at the edges |
| Contributors cannot extend without forking | Stable public APIs + plugin SDK |

---

## What VDE powers

VDE is a **generic visual document platform** capable of producing any printable document:

- Prescriptions, bills, certificates, lab reports, discharge summaries
- Referral letters, invoices, shipping labels, business forms, contracts
- Identity cards, labels, reports, and future document types via plugins

Application-specific logic (patient data, billing rules, clinic branding workflows) lives in **adapters and host applications**, not in the engine core.

---

## What VDE is explicitly not trying to become

See [Non-Goals](./08-non-goals.md) for the full list. In summary:

- **Not** an incremental refactor of the MyOPIP prescription builder
- **Not** a desktop publishing application (InDesign, Scribus)
- **Not** a word processor or rich-text authoring suite
- **Not** an HTML/CSS layout engine clone
- **Not** a general-purpose UI framework or design tool for screens
- **Not** a replacement for MyOPIP until adapters and migration paths are complete

The existing MyOPIP visual builder continues to operate unchanged until Phase 7 adapters explicitly bridge it to VDE.

---

## Success criteria

VDE succeeds when:

1. The same document JSON renders to visually equivalent PDF, HTML, and SVG (within defined tolerance policies)
2. A third-party Django or FastAPI app can embed VDE with no MyOPIP-specific imports
3. A new element type can be added entirely through a plugin — no core engine edits
4. Every pipeline layer is unit-testable in isolation
5. Saved documents from v1 schema upgrade deterministically through migrations
6. An AI agent or new contributor can implement an RFC using only Phase 0 + that RFC

---

## Long-term objective

Transform the visual document capability into a **production-grade, open-source document engine** (Phase 8) that communities and products can embed, extend, and trust — with MyOPIP as the first major adopter, not the only possible host.
