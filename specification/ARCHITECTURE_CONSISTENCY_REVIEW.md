# Architecture Consistency Review — RFC-001 through RFC-005

> **Status:** Complete (2026-07-05)  
> **Gate:** RFC-006 authoring requires this review + [ADR-012](./phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md) + [Architecture Validation](./architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md)  
> **Scope:** Document Schema, Layout, Style, Spatial, Constraint models

This is **not an RFC**. It records formal verification that RFC-001–005 form a coherent **document compiler** before Render Tree specification begins.

---

## Platform assessment

The VDE specification is no longer isolated documentation — it defines a **platform** with a proper **Intermediate Representation (IR) pipeline**:

```
Document (RFC-001)
    ↓
Normalization
    ↓
┌─────────────────────────────────────────────────────────┐
│  Intermediate Representations (IRs)                      │
│                                                         │
│  IR-1  LLT   Logical Layout Tree       (RFC-002)       │
│  IR-2  RSM   Resolved Style Model      (RFC-003)       │
│  IR-3  RSMo  Resolved Spatial Model    (RFC-004)       │
│  IR-4  RCM   Resolved Constraint Model (RFC-005)       │
└─────────────────────────────────────────────────────────┘
    ↓
Constraint Resolution (implementation — not RFC-005)
    ↓
┌─ Proposed IR-4.5 (ADR-012 — not normative yet) ─────────┐
│  RGM   Resolved Geometry Model                           │
│        rectangles, positions, clips, resolved transforms │
└─────────────────────────────────────────────────────────┘
    ↓
IR-5  Render Tree (RFC-006 — planned)
    ↓
Renderer (RFC-008 — planned)
```

**Key principle:** **LLT owns hierarchy.** RSM, RSMo, and RCM **annotate** — they never replace structure. Annotations increase; hierarchy never changes across IR stages.

After IR-1, artifacts represent **semantic program state**, not raw documents — analogous to compiler IR.

---

## Intermediate Representations (IRs)

| Abbr | Full name | RFC | Kind |
|------|-----------|-----|------|
| **LLT** | Logical Layout Tree | RFC-002 | Tree — **owns hierarchy** |
| **RSM** | Resolved Style Model | RFC-003 | Map — appearance |
| **RSMo** | Resolved Spatial Model | RFC-004 | Annotation — space |
| **RCM** | Resolved Constraint Model | RFC-005 | Annotation — relationships |
| **RGM** | Resolved Geometry Model | *ADR-012 proposed* | Numeric geometry — renderer-independent |
| **Render Tree** | Render Tree | RFC-006 | Draw list — **what to draw** |

IRs are immutable, deterministic, serializable to canonical JSON. No renderer state, binding values, or paint commands in IR-1–4.

---

## Proposed Resolved Geometry Model (RGM)

**Problem:** RCM contains **relationships**. Render Tree contains **paint commands**. Something must produce **rectangles, positions, sizes, clip regions, resolved transforms**.

That layer is neither constraints nor painting.

**Recommendation (ADR-012):** Introduce **RGM** between RCM and Render Tree:

| Layer | Question answered |
|-------|-------------------|
| RCM | What relationships must hold? |
| RGM | Where does everything finally exist? |
| Render Tree | What to draw? |

All renderers (ReportLab, HTML, SVG, Canvas, WebGPU) consume **geometry**, not constraints.

**RFC numbering:** RFC-006 remains Render Tree. RGM may be absorbed into RFC-006 or assigned RFC-016+ — **no renumbering** of fixed RFC index without ADR.

---

## Review checklist (§1 — RFC-001–004)

| # | Criterion | Status |
|---|-----------|--------|
| 1 | Every concept has one owner RFC | ✅ Pass |
| 2 | No duplicated definitions | ✅ Pass |
| 3 | No conflicting terminology | ✅ Pass |
| 4 | Pipeline I/O explicit | ✅ Pass |
| 5 | Every IR immutable | ✅ Pass |
| 6 | Every transformation one-way | ✅ Pass |
| 7 | Every RFC has Dependencies section | ✅ Pass |
| 8 | Invariants referenced downstream | ✅ Pass |

---

## Review checklist (§2 — RFC-005)

| # | Criterion | Status |
|---|-----------|--------|
| 1 | IR-4 (RCM) annotates without mutating IR-1/2/3 | ✅ Pass |
| 2 | Constraint domains don't overlap RFC-002 layout ownership | ✅ Pass |
| 3 | Constraint vocabulary doesn't duplicate RFC-004 spatial relationships | ✅ Pass — constraints express *enforceable intent*; RFC-004 defines *topological meaning* |
| 4 | Constraint tokens vs spatial tokens distinct | ✅ Pass |
| 5 | RFC-006 inputs explicit (RCM + geometry) | ✅ Pass — RGM proposed in ADR-012 |
| 6 | No solving algorithms in RFC-005 | ✅ Pass |

---

## Concept ownership

| Concept | Owner RFC |
|---------|-----------|
| Document schema | RFC-001 |
| Logical layout, LLT | RFC-002 |
| Style, RSM, style tokens | RFC-003 |
| Space, RSMo, spatial tokens | RFC-004 |
| Constraints, RCM, constraint tokens | RFC-005 |
| Resolved geometry (RGM) | ADR-012 proposed → RFC-006 or RFC-016+ |
| Render tree, painting | RFC-006 |
| Constraint solving | Implementation (satisfies RFC-005 semantics) |

---

## Pipeline I/O

| Stage | Input | Output |
|-------|-------|--------|
| Layout | Normalized document | **LLT** (IR-1) |
| Style | Normalized document | **RSM** (IR-2) |
| Spatial | LLT (+ RSM hints) | **RSMo** (IR-3) |
| Constraints | LLT + RSM + RSMo + document | **RCM** (IR-4) |
| Constraint resolution | IR-1..4 | **RGM** (proposed) |
| Render tree | IRs + RGM | **Render Tree** (IR-5) |

---

## Architecture freeze (ADR-012)

| Layer | Status |
|-------|--------|
| Phase 0 | Frozen (ADR-011) |
| RFC-001 Document Schema | **Accepted — frozen** |
| RFC-002 Layout Model | **Accepted — frozen** |
| RFC-003 Style Model | **Accepted — frozen** |
| RFC-004 Spatial Model | **Accepted — frozen** |
| RFC-005 Constraint Model | **Accepted — frozen** |
| RFC-006+ | Execute architecture; changes via ADR only |

**From this point:** Validate through prototype implementations rather than continued architecture refinement.

---

## Gate decision

**RFC-001 through RFC-005 are architecturally consistent and Accepted.**

**RFC-006 authoring MAY proceed** subject to RGM placement decision during RFC-006 drafting (absorb vs RFC-016+).

---

## Sign-off

| Milestone | Date |
|-----------|------|
| Architecture Review §1 (RFC-001–004) | 2026-07-05 |
| Architecture Review §2 (RFC-001–005) | 2026-07-05 |
| ADR-012 IR Pipeline Freeze | 2026-07-05 |
| RFC-005 Accepted | 2026-07-05 |

---

## Related

- [ADR-012 IR Pipeline Freeze](./phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)
- [RFC Index](./rfcs/README.md)
- RFC-001 through RFC-005
