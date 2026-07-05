# RFC-005: Constraint Model

| Field | Value |
|-------|-------|
| **Status** | **Accepted** |
| **Author(s)** | VDE Architecture |
| **Created** | 2026-07-05 |
| **Updated** | 2026-07-05 |
| **Supersedes** | — (formerly reserved title *Constraint Solver*) |
| **Superseded by** | — |
| **Phase 0 version** | 1.0 |
| **Spec version** | 1.0.0 |
| **Depends on** | [RFC-001](../RFC-001-document-schema/) (Accepted), [RFC-002](../RFC-002-layout-model/) (Accepted), [RFC-003](../RFC-003-style-model/) (Accepted), [RFC-004](../RFC-004-spatial-model/) (Accepted) |

> **Design specification only.** No production code, pseudocode, public APIs, constraint solving algorithms, or optimization.

Use [normative language](../../phase-0/00-engineering-principles.md#normative-language). Terminology from [Glossary](../../phase-0/03-glossary.md) and prior RFCs — not redefined here.

---

## Abstract

RFC-005 defines the **constraint model** for VDE: what **constraints mean** — vocabulary, domains, categories, scope, ownership, priority, inheritance, composition, and validation — without defining how constraints are solved. It specifies **constraint tokens**, **constraint domains**, and the **Resolved Constraint Model (RCM)** output contract consumed by RFC-006. Constraints **annotate** the spatial model; they never mutate IRs (LLT, RSM, RSMo) and never compute geometry.

VDE is a **document compiler**. RFC-005 is the semantic constraint layer — analogous to a type system's relationship rules, not the optimizer that enforces them.

---

## Motivation

RFC-001 reserves `layout.constraints[]` with grammar deferred to RFC-005. RFC-004 defines space (RSMo) but not relational rules between objects. MyOPIP encoded relationships implicitly via `position_mode`, canvas Y-order, and type routing.

Without RFC-005:

- Implementations embed ad hoc spatial rules in layout or render code
- Cassowary/Kiwi/SAT choices would leak into the specification
- RFC-006 (Render Tree) would merge unspecified constraint semantics

RFC-005 defines **what constraints mean**. Implementation teams choose any solver provided it satisfies this specification.

---

## Goals

- Define constraints as declarative, immutable, renderer-independent relationships
- Specify constraint identity, domains, categories, scope, and ownership
- Define priority, strength, lifecycle, inheritance, and composition semantics
- Produce **Resolved Constraint Model (RCM)** from IRs + document constraints
- Provide canonical **constraint vocabulary**
- Remain free of algorithms, matrices, coordinates, and numeric weights

---

## Non-goals

RFC-005 MUST NOT define:

| Topic | Owner |
|-------|-------|
| Constraint **solving** algorithms | Implementation |
| Cassowary, Kiwi, SAT, graph reduction | Implementation |
| Optimization, incremental solving | Implementation |
| Numeric geometry, coordinates, matrices | Implementation (post-RCM) |
| Layout algorithms (flow, grid, flex) | RFC-002 + implementation |
| Rendering, painting | RFC-006, RFC-008 |
| Pagination constraint semantics | RFC-010 (reserved category) |
| Binding-driven visibility | RFC-009 |

Link: [Phase 0 Non-Goals](../../phase-0/08-non-goals.md).

---

## Background

[Glossary: Constraint](../../phase-0/03-glossary.md#constraint) defines constraints as declarative spatial/sizing relationships. RFC-001 stores constraint objects in `elements[].layout.constraints[]` (empty in v1.0.0). RFC-005 defines the grammar and semantics those objects must follow.

See [Terminology Mapping](../../phase-0/04-terminology-mapping.md).

---

## Terminology

[Glossary: Constraint](../../phase-0/03-glossary.md#constraint) · [Layout](../../phase-0/03-glossary.md#layout) · [Geometry](../../phase-0/03-glossary.md#geometry) · [Element](../../phase-0/03-glossary.md#element) · [Container](../../phase-0/03-glossary.md#container) · [Group](../../phase-0/03-glossary.md#group) · [Page](../../phase-0/03-glossary.md#page)

**Sub-terms introduced in RFC-005:**

| Term | Meaning |
|------|---------|
| **Constraint model** | Complete abstract constraint system for one document |
| **Resolved Constraint Model (RCM)** | IR-4 output — validated, composed constraint set with resolved semantics |
| **Constraint set** | Collection of constraints applied together — not a geometric solution |
| **Constraint domain** | Top-level namespace (`spatial`, `structural`, `visual`, `document`, `interaction`) |
| **Constraint category** | Sub-classification within a domain (position, size, alignment, …) |
| **Constraint token** | Named symbolic target (e.g. `SafeArea`, `HeaderBand`) — origin undefined here |
| **Constraint owner** | Document object or plugin that declares the constraint |
| **Strength / priority** | Logical required / preferred / optional — no numeric weights |

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | Constraint model MUST consume LLT, RSM, and RSMo without mutating them |
| FR-2 | Constraint model MUST consume RFC-001 `layout.constraints[]` declarations |
| FR-3 | Constraint model MUST produce one RCM per document |
| FR-4 | Every constraint MUST have stable `constraint_id` |
| FR-5 | RCM MUST NOT contain solved coordinates or numeric geometry |
| FR-6 | RCM MUST NOT modify LLT hierarchy, RSM entries, or RSMo spaces |
| FR-7 | Same IRs + same document constraints MUST yield identical RCM (determinism) |
| FR-8 | Constraint vocabulary MUST be classified by domain and category |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | RCM construction MUST be O(n) in constraint count |
| NFR-2 | RCM MUST be serializable to canonical JSON interchange format |

---

## Constraint invariants

| ID | Invariant |
|----|-----------|
| CON-1 | Constraints are immutable once recorded in RCM |
| CON-2 | Constraints MUST NOT mutate any IR (LLT, RSM, RSMo) |
| CON-3 | Every constraint has a stable unique `constraint_id` within the document |
| CON-4 | Constraint ownership is unique — one primary owner per constraint |
| CON-5 | Constraint target references MUST resolve to LLT nodes, RSMo spaces, or declared tokens |
| CON-6 | Constraint relationships are deterministic for given inputs |
| CON-7 | RCM MUST NOT contain solver state, iteration counts, or numeric weights |
| CON-8 | RCM MUST NOT contain render commands or binding values |
| CON-9 | Disabled constraints MUST remain in RCM with `enabled: false` |
| CON-10 | Constraint resolution (solving) is a separate phase — output is not RCM |

Link: [Engine Invariants](../../phase-0/10-engine-invariants.md).

---

## Architecture

### 1. Constraint philosophy

| Principle | Statement |
|-----------|-----------|
| Relational | Constraints describe relationships between objects or regions |
| Declarative | Constraints state intent; they do not compute results |
| Immutable | RCM is a snapshot; changes require re-resolution |
| Non-geometric | Constraints never own coordinates or bounding boxes |
| Non-mutating | IRs are read-only inputs |
| Renderer-independent | No PDF/HTML-specific constraint operators |
| Deterministic | Same inputs → same RCM |
| Algorithm-independent | Cassowary, Kiwi, SAT, etc. are implementation choices |

### 2. Constraint pipeline

See [diagrams/constraint-pipeline.md](./diagrams/constraint-pipeline.md).

```
LLT (IR-1)  ──┐
RSM (IR-2)  ──┼──→ Constraint Model (RFC-005) → RCM (IR-4)
RSMo (IR-3) ──┘           ↓
                  Constraint Resolution (implementation — out of scope)
                           ↓
                  Render Model (RFC-006)
```

| Stage | RFC-005 input | RFC-005 output |
|-------|---------------|----------------|
| **Input** | LLT, RSM, RSMo; RFC-001 `constraints[]`; plugin constraints | — |
| **Output** | — | **Resolved Constraint Model (RCM)** |

RFC-005 **annotates** RSMo with constraint semantics. It does **not** solve constraints.

---

## Data model

### 3. Constraint identity

Every constraint object MUST expose:

| Field | Required | Semantics |
|-------|----------|-----------|
| `constraint_id` | MUST | Stable unique identifier |
| `type` | MUST | Vocabulary type (§B) — e.g. `below`, `equal_width` |
| `domain` | MUST | Constraint domain (§3.1) |
| `category` | MUST | Category within domain (§4) |
| `owner` | MUST | Declaring object — `{ kind, source_id }` |
| `targets` | MUST | One or more targets — object refs or tokens |
| `priority` | MUST | `required`, `preferred`, `optional` |
| `strength` | MUST | Same enum as priority — logical satisfiability class |
| `enabled` | MUST | Boolean — lifecycle (§12) |
| `metadata` | MAY | Opaque extension — plugin-owned |

No numeric weights. No solver hints.

#### 3.1 Constraint domains

See [diagrams/constraint-domains.md](./diagrams/constraint-domains.md).

| Domain | Scope |
|--------|-------|
| `spatial` | Position, size, alignment in space |
| `structural` | Parent/child, containment, ordering |
| `visual` | Visibility, layering — **mostly reserved** |
| `document` | Page, section, region-level rules |
| `interaction` | Selection, locking — editor-oriented |

Every constraint MUST declare exactly one domain.

---

### 4. Constraint categories

| Category | Domain(s) | Purpose |
|----------|-----------|---------|
| `position` | spatial | Relative placement |
| `size` | spatial | Dimensional relationships |
| `alignment` | spatial | Axis alignment |
| `spacing` | spatial | Gap and inset relationships |
| `containment` | spatial, structural | Inside/outside/contains |
| `relationship` | spatial, structural | Topological relationships |
| `transformation` | spatial | Transform relationships — semantic only |
| `visibility` | visual | **Reserved** — RFC-009 interaction |
| `pagination` | document | **Reserved** — RFC-010 |
| `ordering` | structural | Sequential order constraints |
| `locking` | interaction | Editor lock semantics |

---

### 5. Position constraints (semantics)

| Type | Meaning |
|------|---------|
| `above` | Owner is above target along primary axis |
| `below` | Owner is below target |
| `left_of` | Owner is to the left of target |
| `right_of` | Owner is to the right of target |
| `same_x` | Owner shares horizontal alignment with target |
| `same_y` | Owner shares vertical alignment with target |
| `center` | Owner centered on target (axis parameter MAY apply) |

Semantic intent only — no coordinate computation.

---

### 6. Size constraints (semantics)

| Type | Meaning |
|------|---------|
| `equal_width` | Owner and targets share width |
| `equal_height` | Owner and targets share height |
| `min_width` | Owner width is at least target/reference |
| `max_width` | Owner width is at most target/reference |
| `min_height` | Owner minimum height relationship |
| `max_height` | Owner maximum height relationship |
| `fill_width` | Owner expands to fill available horizontal space |
| `fill_height` | Owner expands to fill available vertical space |
| `fit_content` | Owner sizes to content intrinsic preference |

---

### 7. Alignment constraints (semantics)

| Value | Meaning |
|-------|---------|
| `start` | Align to start of axis |
| `center` | Center on axis |
| `end` | Align to end of axis |
| `baseline` | Text baseline alignment — defers to RFC-012 metrics |
| `stretch` | Expand to fill cross-axis space |

Used as constraint `type` or `alignment` parameter on alignment-category constraints.

---

### 8. Relationship constraints (semantics)

| Type | Meaning |
|------|---------|
| `contains` | Owner region logically contains target |
| `inside` | Owner is inside target region |
| `outside` | Owner is outside target region |
| `adjacent` | Owner shares edge with target without overlap |
| `overlaps` | Owner and target intersect |
| `disjoint` | Owner and target do not intersect |
| `touches` | Boundaries meet |

Aligns with RFC-004 spatial relationships — constraints express enforceable intent.

---

### 9. Constraint scope

Legal target kinds:

| Target kind | Allowed | Notes |
|-------------|---------|-------|
| **Element** | ✅ | Primary constraint participant |
| **Container** | ✅ | Region and layout constraints |
| **Page** | ✅ | Page-level bands and margins |
| **Document** | ✅ | Document-wide rules (rare) |
| **Group** | ✅ | Multi-element constraints |
| **Spatial token** | ✅ | `{ "token": "SafeArea" }` — RFC-004 tokens |
| **Constraint token** | ✅ | `{ "token": "HeaderBand" }` — §D |
| **Space (`space_id`)** | ✅ | RSMo coordinate space reference |

**Illegal:**

- Cross-document references
- Targets outside LLT/RSMo unless token
- Element targeting object on different page without `pagination` domain (reserved)

---

### 10. Constraint ownership

| Owner source | Rule |
|--------------|------|
| **Document** | Document-level constraints in root or `extensions.constraints` |
| **Page** | Page-scoped band and margin constraints |
| **Container** | Region fill, clip, child arrangement |
| **Element** | RFC-001 `layout.constraints[]` — primary v1.0.0 source |
| **Group** | Keep-together, shared alignment |
| **Plugin** | Via `extensions.constraints` — MUST register types in RFC-007 |

**Ownership rule:** Exactly one `owner` per constraint. Owner is responsible for constraint lifecycle. Targets are referenced, not owners.

---

### 11. Constraint priority

Logical priority / strength (same enum — no numeric weights):

| Level | Meaning |
|-------|---------|
| `required` | MUST be satisfied; unsatisfiable → validation error at resolution phase |
| `preferred` | SHOULD be satisfied; MAY be relaxed with warning |
| `optional` | MAY be ignored by constraint resolution if permitted |

Maps to [Constraint capability levels](#constraint-capability-levels). No solving strategy defined.

---

### 12. Constraint lifecycle

| State | Meaning |
|-------|---------|
| **Created** | Constraint declared in document or plugin defaults |
| **Inherited** | Constraint copied from ancestor context (§14) |
| **Disabled** | `enabled: false` — present in RCM but inactive |
| **Removed** | Absent from document — not in RCM |
| **Migrated** | ID preserved across schema migration with mapping log |
| **Versioned** | `constraint_id` stable; definition MAY evolve via schema version |

RCM includes all non-removed constraints with current lifecycle state.

---

### 13. Constraint validation

Errors use category `constraint` ([Error Model](../../phase-0/15-error-model.md)).

| Code | Severity | Condition |
|------|----------|-----------|
| `CONSTR_CYCLE` | error | Constraint dependency cycle (semantic graph) |
| `CONSTR_UNKNOWN_TARGET` | error | Target ID or token unresolved |
| `CONSTR_CROSS_PAGE` | error | Illegal cross-page reference (non-pagination domain) |
| `CONSTR_ILLEGAL_OWNER` | error | Owner kind cannot declare this constraint type |
| `CONSTR_DUPLICATE_ID` | error | Duplicate `constraint_id` |
| `CONSTR_CONFLICTING_DEF` | error | Same owner + type + targets with contradictory parameters |
| `CONSTR_UNKNOWN_TYPE` | error | Type not in vocabulary or plugin registry |
| `CONSTR_DOMAIN_MISMATCH` | error | Type incompatible with declared domain |
| `CONSTR_SCOPE_VIOLATION` | error | Target kind illegal for constraint type |
| `CONSTR_REQUIRED_UNSATISFIABLE` | warning | Required constraint flagged unsatisfiable — resolution phase |

Validation produces RCM; unsatisfiability detection MAY occur in resolution phase for `CONSTR_REQUIRED_UNSATISFIABLE`.

---

### 14. Constraint inheritance

| Concept | Semantics |
|---------|-----------|
| **Inherit** | Child objects receive container/page constraints as context |
| **Override** | Child declares constraint superseding inherited rule for its subtree |
| **Merge** | Multiple constraints coexist in constraint set — see composition |
| **Mask** | Child `enabled: false` on inherited constraint ID disables for subtree |
| **Compose** | Inherited + declared constraints form RCM constraint set |

Inheritance flows **down** LLT hierarchy and **down** RSMo space tree. Siblings do not inherit from each other.

No merge algorithms — semantic rules only.

---

### 15. Constraint composition

Multiple constraints coexist in a **constraint set**:

```
Constraint A + Constraint B + Constraint C  →  Constraint Set  →  RCM
```

| Rule | Semantics |
|------|-----------|
| Accumulation | All enabled constraints included in RCM |
| Independence | Constraints do not cancel unless validation flags conflict |
| Conflict | `CONSTR_CONFLICTING_DEF` when same relationship declared twice with incompatible params |
| Precedence | `required` > `preferred` > `optional` for resolution phase — not RCM filtering |
| Domain isolation | Constraints in different domains do not implicitly interact |

RCM is the composed set — **not** a solution.

---

### 16. Constraint output — Resolved Constraint Model (RCM)

RFC-005 **produces** RCM. RFC-006 **consumes** RCM (with solved geometry from implementation resolution phase).

#### Abstract data model

RCM is an **abstract, immutable constraint annotation** over IRs — IR-4 in the [IR pipeline](../../ARCHITECTURE_CONSISTENCY_REVIEW.md#intermediate-representations-irs).

> JSON is the **canonical interchange format**. Implementations MAY use other internal representations.

```json
{
  "rcm_version": "1.0.0",
  "document_id": "<uuid>",
  "constraints": [],
  "constraint_sets": [],
  "validation_report": { "ok": true, "errors": [], "warnings": [] }
}
```

RCM MUST NOT contain: solved `x`/`y`/`width`/`height`, transformation matrices, solver iterations, layout results.

#### Determinism

Same LLT + RSM + RSMo + document constraints → byte-identical canonical RCM JSON.

Examples: [examples/](./examples/) (`*.rcm.json`).

---

### 17. Reserved future features

| Feature | Reserved |
|---------|----------|
| Animation constraints | `domain: temporal` |
| Responsive constraints | `breakpoint_ref` |
| Temporal constraints | time-varying relationships |
| Accessibility constraints | `a11y.*` |
| Multi-page constraints | `domain: pagination` full semantics |
| Table constraints | row/column span rules |
| Flow constraints | flow-specific auto-layout |
| Auto-layout constraints | solver-owned bundles |

---

## Constraint vocabulary

Canonical standardized `type` values (v1.0.0):

**Position:** `above`, `below`, `left_of`, `right_of`, `same_x`, `same_y`, `center`

**Size:** `equal_width`, `equal_height`, `min_width`, `max_width`, `min_height`, `max_height`, `fill_width`, `fill_height`, `fit_content`

**Alignment:** `align_start`, `align_center`, `align_end`, `align_baseline`, `align_stretch`

**Relationship:** `contains`, `inside`, `outside`, `adjacent`, `overlaps`, `disjoint`, `touches`

**Structural:** `order_before`, `order_after`, `keep_together`

**Transformation:** `same_rotation`, `same_scale` — semantic only

Plugin types MUST register via RFC-007 — MUST NOT collide with canonical types.

---

## Constraint capability levels

Parallel to RFC-003 style capabilities:

| Level | Constraint resolution behaviour |
|-------|--------------------------------|
| `required` | MUST satisfy or fail resolution |
| `preferred` | SHOULD satisfy; MAY warn |
| `optional` | MAY ignore if engine policy permits |

Engines declare which optional constraint types they support (RFC-008 future).

---

## Constraint tokens

**Constraint tokens** reference named regions — parallel to spatial tokens (RFC-004):

| Token | Intended use |
|-------|--------------|
| `SafeArea` | Printable safe region |
| `HeaderBand` | Header overlay band |
| `BodyRegion` | Main body flow region |
| `FooterRegion` | Footer overlay band |

Targets MAY use `{ "token": "HeaderBand" }` instead of object IDs.

RFC-005 establishes reference capability only — token definitions deferred to Theme/master page RFCs.

---

## APIs

**Not applicable.**

---

## Algorithms

**Not applicable.** RFC-005 defines semantics. Solving algorithms are implementation details.

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Title "Constraint Solver" | Implies algorithms; this RFC is semantic model only |
| Embed constraints in RSMo | Blurs space vs relationship concerns |
| Numeric weights (Cassowary strength) | Implementation detail; logical priority sufficient for spec |
| Flat constraint namespace | Domains prevent unbounded vocabulary collision |
| RCM includes solved geometry | Blurs RCM vs resolution output |

---

## Security

Constraint count inherits RFC-001 document limits. Target references MUST be validated against LLT to prevent injection of arbitrary IDs.

---

## Performance

RCM construction MUST be O(n) in constraint count (NFR-1).

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | Each `CONSTR_*` validation rule |
| Golden | IRs + document → canonical RCM JSON |
| Determinism | Identical RCM for identical inputs |
| Invariant | CON-* invariants |
| Vocabulary | Unknown type → `CONSTR_UNKNOWN_TYPE` |
| Domain | Domain/category mismatch fixtures |

---

## Migration

MyOPIP implicit relationships (`position_mode`, Y-order stickiness) map to explicit constraints during RFC-001 migration. Migration SHOULD emit `below`, `inside`, and `fill_width` constraints where previously implicit.

---

## Future work

- RFC-010 pagination constraint category
- Plugin constraint registry (RFC-007)
- Second architecture review RFC-001–005 before RFC-006

---

## Resolved decisions

| ID | Decision |
|----|----------|
| **OQ-1** | `constraint_sets[]` MAY appear in RCM interchange for debugging — optional. |
| **OQ-2** | `priority` and `strength` MUST be identical in v1.0.0; `strength` is a semantic alias. |
| **Arch-1** | Terminology: **IR** (not IDR) — see [ADR-012](../../phase-0/adr/ADR-012-intermediate-representation-pipeline-freeze.md). |
| **Arch-2** | **RGM** (Resolved Geometry Model) proposed between RCM and Render Tree — ADR-012; RFC-006 decides placement. |

---

## Examples

| File | Description |
|------|-------------|
| [below-constraint.rcm.json](./examples/below-constraint.rcm.json) | `below` position constraint |
| [center-alignment.rcm.json](./examples/center-alignment.rcm.json) | Horizontal center alignment |
| [equal-width.rcm.json](./examples/equal-width.rcm.json) | `equal_width` size constraint |
| [group-constraints.rcm.json](./examples/group-constraints.rcm.json) | Group keep-together |
| [container-constraints.rcm.json](./examples/container-constraints.rcm.json) | Container + spatial tokens |
| [page-constraints.rcm.json](./examples/page-constraints.rcm.json) | Page-level band constraints |

Diagrams: [diagrams/](./diagrams/).

---

## Dependencies on Other RFCs

| Relationship | RFC | Detail |
|--------------|-----|--------|
| **Consumes** | [RFC-001](../RFC-001-document-schema/) | `layout.constraints[]`, object IDs, pages, groups |
| **Consumes** | [RFC-002](../RFC-002-layout-model/) | **LLT** — hierarchy for scope and inheritance |
| **Consumes** | [RFC-003](../RFC-003-style-model/) | **RSM** — read-only; constraints do not alter styles |
| **Consumes** | [RFC-004](../RFC-004-spatial-model/) | **RSMo** — spaces, relationships, spatial tokens |
| **Produces** | — | **Resolved Constraint Model (RCM)** — IR-4; input to RFC-006 |
| **Deferred** | [RFC-006](../RFC-006-render-model/) | Consumes RCM + RGM; produces RM |
| **Deferred** | [RFC-007](../RFC-007-plugin-system/) | Plugin constraint types and validators |
| **Deferred** | [RFC-009](../RFC-009-data-binding/) | Visibility constraints |
| **Deferred** | [RFC-010](../RFC-010-pagination/) | Pagination constraint category |
| **Must not redefine** | RFC-001 | `constraints` array location, document schema |
| **Must not redefine** | RFC-002 | LLT, layout roles, flow semantics |
| **Must not redefine** | RFC-003 | RSM, style tokens |
| **Must not redefine** | RFC-004 | RSMo, spatial tokens, coordinate spaces |
| **Must not redefine** | RFC-006+ | Render tree, painting, solved geometry format |

---

## References

- [RFC-001 Document Schema](../RFC-001-document-schema/)
- [RFC-002 Layout Model](../RFC-002-layout-model/)
- [RFC-003 Style Model](../RFC-003-style-model/)
- [RFC-004 Spatial Model](../RFC-004-spatial-model/)
- [Architecture Consistency Review](../../ARCHITECTURE_CONSISTENCY_REVIEW.md)
- [RFC Index](../README.md)
- [Error Model](../../phase-0/15-error-model.md)
- [Glossary: Constraint](../../phase-0/03-glossary.md#constraint)
