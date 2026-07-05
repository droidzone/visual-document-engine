# Architecture Validation Report

> **Status:** Complete (2026-07-05)  
> **Scope:** RFC-001 through RFC-005 + proposed RGM + planned RFC-006  
> **Gate cleared for:** RFC-006 Render Model authoring  
> **Terminology:** IR-6 = Render Model per [ADR-015](../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)

This report consolidates all nine architecture validation checks. Supporting artifacts live in this directory.

---

## Executive summary

The first five RFCs form a **complete and coherent semantic pipeline**. No unresolved ownership conflicts. No accidental information loss across stages. RFC-006 should integrate prior IR outputs rather than invent new architecture.

| Validation | Result | Artifact |
|------------|--------|----------|
| 1. Complete data flow | ✅ Pass | [DATA_FLOW_WALKTHROUGH.md](./DATA_FLOW_WALKTHROUGH.md) |
| 2. Ownership matrix | ✅ Pass | [OWNERSHIP_MATRIX.md](./OWNERSHIP_MATRIX.md) |
| 3. Transformation matrix | ✅ Pass | [TRANSFORMATION_MATRIX.md](./TRANSFORMATION_MATRIX.md) |
| 4. Information flow diagram | ✅ Pass | [diagrams/information-flow.md](./diagrams/information-flow.md) |
| 5. Traceability | ✅ Pass (3 follow-ups noted) | [TRACEABILITY_MATRIX.md](./TRACEABILITY_MATRIX.md) |
| 6. Immutability audit | ✅ Pass | §6 below |
| 7. Extension audit | ✅ Pass | §7 below |
| 8. Error propagation | ✅ Pass | §8 below |
| 9. Pipeline complexity | ✅ Pass | §9 below |

**Follow-ups for RFC-006 (not blockers):**

1. Normative RGM schema (ADR-012 → RFC-006 or RFC-016)
2. Binding evaluation contract (RFC-009)
3. Canvas-mode flow vs absolute y resolution policy (implementation)

---

## 1. Complete data flow

**Method:** Walk [single-page-prescription.json](../rfcs/RFC-001-document-schema/examples/single-page-prescription.json) — a real migrated MyOPIP prescription — through Document → LLT → RSM → RSMo → RCM → RGM → Render Tree → PDF.

**Result:** ✅ Pass. See [DATA_FLOW_WALKTHROUGH.md](./DATA_FLOW_WALKTHROUGH.md).

**Key finding:** Eight elements, mixed overlay + flow layout, empty author styles (theme-driven), empty constraint arrays — all stages have well-defined inputs and outputs. Editor-only data (groups, interaction flags) correctly drops before render pipeline.

---

## 2. Ownership matrix

**Method:** Map every concept to exactly one owner RFC.

**Result:** ✅ Pass. See [OWNERSHIP_MATRIX.md](./OWNERSHIP_MATRIX.md).

**Key finding:** Overlapping concepts (page margin, z_index, element position) have explicit handoff: RFC-001 declares → RFC-004/RFC-005 annotate → RGM resolves → Render Tree consumes.

---

## 3. Transformation matrix

**Method:** For each stage document Consumes / Produces / Never Modifies.

**Result:** ✅ Pass. See [TRANSFORMATION_MATRIX.md](./TRANSFORMATION_MATRIX.md).

**Key finding:** LLT owns hierarchy; RSM, RSMo, RCM annotate without mutating prior IRs. Constraint resolution and RGM are separate implementation stages with read-only IR access.

---

## 4. Information flow

**Method:** Single annotated diagram showing what each stage adds.

**Result:** ✅ Pass. See [diagrams/information-flow.md](./diagrams/information-flow.md).

This diagram is the **primary pipeline reference** for contributors.

---

## 5. Traceability

**Method:** Track ten properties across all stages: font_size, x position, margins, z_index, opacity, group, page, plugin, binding, constraint.

**Result:** ✅ Pass. See [TRACEABILITY_MATRIX.md](./TRACEABILITY_MATRIX.md).

**Leaks found:** None. **Follow-ups:** RGM schema, binding timing, optional group constraints.

---

## 6. Immutability audit

Every pipeline artifact and whether it can change after creation.

| Object | Mutable? | Why |
|--------|----------|-----|
| **Document** | Yes (editor) | Persisted source; only mutable via save/migration |
| **Normalized document** | No | Snapshot for pipeline run; new run = new snapshot |
| **LLT (IR-1)** | No | ADR-001; deterministic function of document |
| **RSM (IR-2)** | No | Immutable map; recomputed on re-run |
| **RSMo (IR-3)** | No | Immutable annotation layer |
| **RCM (IR-4)** | No | Immutable constraint set |
| **Solver state** | No | Internal ephemeral; not an interchange IR |
| **RGM** | No | Immutable geometry snapshot (proposed) |
| **Render Tree (IR-5)** | No | Immutable draw list |
| **Renderer output** | N/A | Bytes are output, not IR |

**Pipeline run rule:** A compile produces a new immutable IR chain. Partial mutation of any IR is forbidden (ADR-001, ADR-012).

**Editor vs compiler:** The editor mutates Document only. IRs are always derived, never edited in place.

**Result:** ✅ Pass — consistent immutability model across all stages.

---

## 7. Extension audit

Can third-party plugins extend each layer?

| Layer | Extensible? | How |
|-------|-------------|-----|
| **Document** | Yes | `plugin_type`, plugin payload fields, `extensions` namespace (RFC-001, RFC-007) |
| **Style** | Yes | Plugin default styles, style catalog entries, `style.extensions` (RFC-003) |
| **Layout** | Limited | New container kinds require RFC-002 amendment; plugin elements participate via standard LLT nodes |
| **Space** | Yes | Spatial tokens, plugin spatial defaults (RFC-004) |
| **Constraints** | Yes | Plugin constraint kinds via RFC-007 registry → RFC-005 vocabulary extension |
| **Render Tree** | Yes | Plugin content renderers consume plugin_type from tree nodes (RFC-006, RFC-007) |
| **Renderer** | Yes | Backend adapters (RFC-008) |

**What plugins cannot do:**

- Mutate IRs in place
- Bypass validation
- Inject layout algorithms into Render Tree
- Override ownership of core concepts (page, space, style resolution)

**Result:** ✅ Pass — extension model is bounded and documented.

---

## 8. Error propagation

Errors must not disappear silently. Propagation model aligned with [Phase 0 Error Model](../phase-0/15-error-model.md):

```
Validation Error (Document)
    ↓ abort pipeline — no IRs produced
Layout Error (LLT build)
    ↓ abort — LAYOUT_*
Style Error (RSM resolve)
    ↓ abort — STYLE_*
Spatial Error (RSMo build)
    ↓ abort — SPACE_*
Constraint Error (RCM compose)
    ↓ abort — CONSTR_*
Constraint Resolution Error
    ↓ abort — CONSTR_* / geometry
Geometry Error (RGM)
    ↓ abort — geometry
Binding Error
    ↓ abort or fallback per RFC-009 policy
Render Tree Error
    ↓ abort — RTREE_*
Render Error (Renderer)
    ↓ abort — RENDER_* — Render Tree unchanged
```

| Rule | Description |
|------|-------------|
| **Fail fast at stage boundary** | Stage N error prevents stage N+1 |
| **Error carries context** | `source_id`, stage name, error code |
| **No silent fallback** | Unless explicitly specified (binding fallback string) |
| **Accumulation** | Validation may collect multiple document errors before abort |
| **Warnings vs errors** | Warnings logged; do not produce partial IR unless spec allows |

**Cross-stage example:** Unknown constraint kind → RCM compose fails → no RGM → no Render Tree. Constraint does not silently drop.

**Result:** ✅ Pass — error categories map to pipeline stages.

---

## 9. Pipeline complexity

Each stage must have **one responsibility**. Audit:

| Stage | Responsibility | Dual duty? |
|-------|----------------|------------|
| Normalization | Schema validation + defaults | ✅ Single |
| LLT | Logical hierarchy | ✅ Single |
| RSM | Appearance resolution | ✅ Single |
| RSMo | Spatial annotation | ✅ Single |
| RCM | Constraint vocabulary/composition | ✅ Single |
| Constraint resolution | Solve relationships | ✅ Single (implementation) |
| RGM | Numeric geometry | ✅ Single (proposed) |
| Render Tree | Compose draw list | ✅ Single |
| Renderer | Backend encoding | ✅ Single |

**Previously flagged risks (resolved):**

| Risk | Resolution |
|------|------------|
| RFC-004 named "Geometry Engine" | Renamed Spatial Model — geometry in RGM |
| RFC-005 named "Constraint Solver" | Renamed Constraint Model — solving is implementation |
| Style in layout tree | RSM is separate map (RFC-003) |
| Constraints in document vs RCM | Document declares; RCM composes |

**Split candidates considered:** None required. RGM separation from RCM is the key split already captured in ADR-012.

**Result:** ✅ Pass — one responsibility per stage.

---

## RFC-006 readiness statement

When RFC-006 begins, the Render Tree specification should define:

```
Render Tree = compose(LLT, RSM, RSMo, RCM, RGM, bound_content)
```

Containing:

- Final resolved hierarchy (from LLT)
- Resolved styles (from RSM)
- Resolved spatial information (from RSMo + RGM)
- Satisfied constraint outcomes (geometry from RGM, not raw RCM)
- Rendering semantics: paint order, clipping, opacity

**Must NOT contain:**

- Layout algorithms
- Constraint solving
- Renderer-specific commands (PDF operators, DOM tags)

---

## Sign-off

| Check | Status |
|-------|--------|
| Architecture sufficient for Render Tree | ✅ |
| No duplicate ownership | ✅ |
| No accidental information loss | ✅ |
| Immutability consistent | ✅ |
| Extension boundaries clear | ✅ |
| Error propagation defined | ✅ |
| Single responsibility per stage | ✅ |

**Recommendation:** Proceed to RFC-006 Render Tree specification.

---

## Related

- [PIPELINE_SPECIFICATION.md](../PIPELINE_SPECIFICATION.md)
- [ARCHITECTURE_CONSISTENCY_REVIEW.md](../ARCHITECTURE_CONSISTENCY_REVIEW.md)
- [ADR-012 IR Pipeline Freeze](../phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md)
