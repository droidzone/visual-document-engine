# Transformation Matrix

> **Validation 3** — For every pipeline stage: Consumes, Produces, Never Modifies.  
> **Status:** Complete (2026-07-05)

## Normalization (pre-IR)

| | |
|---|---|
| **Consumes** | Raw document (editor, migration, import) |
| **Produces** | Normalized document (RFC-001 schema, defaults applied) |
| **Never modifies** | N/A — creates normalized copy; source document unchanged if external |

---

## Stage 2 — LLT Builder (RFC-002)

| | |
|---|---|
| **Consumes** | Normalized document |
| **Produces** | **LLT** (IR-1) — logical layout tree |
| **Never modifies** | Document |

**Information added:** `layout_role`, ordered children, overlay layer structure, flow sequence materialized as tree edges.

**Information not in LLT:** Coordinates, resolved styles, constraint semantics, render commands.

---

## Stage 3 — Style Resolver (RFC-003)

| | |
|---|---|
| **Consumes** | Normalized document, theme token provider |
| **Produces** | **RSM** (IR-2) — map `source_id → resolved_style` |
| **Never modifies** | Document, LLT |

**Information added:** Composed typography/color/border, `style_origin[]`, capability level, `print_profile` slot.

**Information dropped intentionally:** Unresolved token references (error instead).

---

## Stage 4 — Spatial Annotator (RFC-004)

| | |
|---|---|
| **Consumes** | LLT, RSM (read-only hints) |
| **Produces** | **RSMo** (IR-3) |
| **Never modifies** | Document, LLT, RSM |

**Information added:** `spaces[]`, per-node `space_id`, transform/clip declarations, stacking context, spatial inheritance chain.

**Information dropped intentionally:** Nothing from prior IRs — annotations only.

---

## Stage 5 — Constraint Composer (RFC-005)

| | |
|---|---|
| **Consumes** | LLT, RSM, RSMo, document `layout.constraints[]` |
| **Produces** | **RCM** (IR-4) |
| **Never modifies** | Document, LLT, RSM, RSMo |

**Information added:** Composed constraints with `domain`, `priority`, `lifecycle`, canonical `kind` vocabulary.

**Information dropped intentionally:** Invalid/unknown constraint kinds (error); duplicate low-priority overrides (deterministic merge).

---

## Constraint Resolution (implementation — not an RFC)

| | |
|---|---|
| **Consumes** | RCM, RSMo, author positions from document (via LLT node refs) |
| **Produces** | Constraint satisfaction state → feeds RGM |
| **Never modifies** | IR-1, IR-2, IR-3, IR-4 |

**Information added:** Satisfied numeric relationships (internal to solver).

**Information dropped intentionally:** Unsatisfiable constraints (error with `CONSTR_*` / `geometry` category).

---

## Stage 5.5 — Geometry Resolver (proposed RGM)

| | |
|---|---|
| **Consumes** | LLT, RSM, RSMo, RCM, solver output, document layout hints |
| **Produces** | **RGM** — rects, clips, transforms per node |
| **Never modifies** | IR-1 through IR-4 |

**Information added:** Numeric `x`, `y`, `width`, `height`, resolved clip paths, transform matrices.

---

## Stage 6 — Render Tree Builder (RFC-006 — planned)

| | |
|---|---|
| **Consumes** | LLT, RSM, RSMo, RCM, RGM, bound content (RFC-009) |
| **Produces** | **Render Tree** (IR-5) |
| **Never modifies** | All prior IRs |

**Information added:** Paint order, clip stack, resolved content payloads, opacity compositing, repeat/overlay render semantics.

**Information dropped intentionally:** Constraint relationships (already satisfied in RGM); editor behavior flags.

---

## Stage 7 — Renderer (RFC-008 — planned)

| | |
|---|---|
| **Consumes** | Render Tree |
| **Produces** | PDF bytes, HTML, SVG, etc. |
| **Never modifies** | Render Tree |

**Information added:** Backend-specific encoding (PDF operators, DOM nodes).

**Information dropped intentionally:** Nothing required for output — debug metadata optional.

---

## Summary table

| Stage | Consumes | Produces | Never modifies |
|-------|----------|----------|----------------|
| Normalization | Raw document | Normalized document | — |
| LLT | Document | LLT | Document |
| RSM | Document + theme | RSM | Document, LLT |
| RSMo | LLT + RSM | RSMo | Document, LLT, RSM |
| RCM | LLT + RSM + RSMo + doc constraints | RCM | Document, LLT, RSM, RSMo |
| Constraint resolution | RCM + RSMo + hints | Solver state | All IRs |
| RGM | IR-1–4 + solver | RGM | All IRs |
| Render Tree | IR-1–4 + RGM + content | Render Tree | All IRs |
| Renderer | Render Tree | Output bytes | Render Tree |

## Accidental loss check

| Transition | Risk | Mitigation |
|------------|------|------------|
| Document → LLT | Element IDs lost | LLT nodes carry `source_id` |
| Document → RSM | Style keys orphaned | RSM keyed by same `source_id` |
| LLT → RSMo | Hierarchy mismatch | RSMo nodes reference LLT `node_id` |
| RCM → RGM | Constraint semantics lost | Expected — geometry replaces relationships |
| RGM → Render Tree | Clip/transform lost | Render Tree embeds resolved stack |

**Result:** No accidental information loss identified. Intentional drops are documented above.
