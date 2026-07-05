# Non-Goals

> Explicit boundaries prevent scope creep and architectural drift.  
> If a feature is listed here, it requires a major vision revision (new ADR + Phase 0 amendment) before pursuit.

---

## Product category exclusions

VDE is **not**:

| Non-goal | Rationale |
|----------|-----------|
| **Desktop publishing application** | No InDesign-like spread editing, CMYK prepress workflow, or commercial print shop tooling |
| **Word processor** | No general authoring UX for long-form prose, track changes, or collaborative writing |
| **HTML/CSS layout clone** | VDE is not a browser engine; HTML renderer is an export target, not the source of truth |
| **Screen UI design tool** | No responsive web app layouts, component libraries for dashboards, or Figma replacement |
| **Spreadsheet or report BI tool** | Charts may be plugins; pivot tables and analytics are out of scope |
| **Email template builder** | Different medium constraints; adapters could exist elsewhere, not core VDE |

---

## Technical exclusions

| Non-goal | Rationale |
|----------|-----------|
| **Embedding business logic in core** | Prescription rules, billing calculations, HIPAA workflows stay in host apps |
| **Hardcoded MyOPIP element types in core** | All domain elements are plugins |
| **ReportLab as layout authority** | ReportLab is one renderer; layout lives in VDE layers |
| **Mutating documents in-place through pipeline** | Violates immutability principle |
| **Renderer-specific fields in document schema** | e.g. no PDF operator arrays in saved JSON |
| **Single-host database coupling** | Core does not assume Django models or MyOPIP tables |

---

## Process exclusions

| Non-goal | Rationale |
|----------|-----------|
| **Big-bang rewrite of MyOPIP builder** | Parallel greenfield engine; migration via adapters |
| **Implementing without RFCs** | Phase 1 RFCs gate implementation |
| **Skipping Phase 0 vocabulary** | RFCs must use canonical glossary |
| **Undocumented architectural exceptions** | Exceptions require ADRs |

---

## Feature deferrals (not never — not now)

These are **future** capabilities supported by architecture but **not Phase 0–5 goals**:

- Real-time multi-user collaborative editing (CRDT/OT)
- Theme marketplace / plugin marketplace
- Cloud rendering SaaS
- PDF digital signatures and PDF/A compliance
- Full RTL/bidi text layout
- Rich text editing comparable to ProseMirror/Tiptap embedded in core
- Visual animation timeline

Each may arrive post Phase 8 via RFC without pipeline redesign.

---

## What contributors sometimes assume (clarifications)

| Assumption | Reality |
|------------|---------|
| "VDE replaces PrescriptionThemeVisualBuilder immediately" | No — coexists until Phase 7 adapters and migration proven |
| "We can add one more type to `visual_layout.py`" | Legacy path only; VDE uses plugins |
| "Sticky is a property of footer elements" | Sticky is **overlay repeat behavior** on any element |
| "Preview can use a simpler code path" | Preview and production must share the same VDE pipeline for WYSIWYG |
| "HTML output can drive PDF" | PDF is authoritative for print; cross-renderer consistency is tested, not HTML-first |

---

## Amending non-goals

To pursue something listed here:

1. Open discussion documenting user need and alternatives
2. Write ADR proposing vision change
3. Update [Project Vision](./01-project-vision.md) and this document
4. Add or supersede relevant RFC

---

## Related

- [Project Vision](./01-project-vision.md) — what VDE *is* trying to become
- [Design Philosophy](./02-design-philosophy.md) — how VDE is built
