# Stage 2 Acceptance Review — Logical Layout Tree (LLT)

> **Review date:** 2026-07-05  
> **Implementation:** `implementations/reference-interpreter/` — `stage2_llt.py`, `stages/llt/`  
> **Normative source:** [RFC-002 Layout Model](../../specification/rfcs/RFC-002-layout-model/)  
> **Verdict:** **Accepted — Stage 2 Frozen** (2026-07-05, [ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md))

---

## Executive summary

The Stage 2 implementation **follows RFC-002** for its core mission: convert a normalized RFC-001 document into a deterministic logical hierarchy without geometry, styles, constraints, or rendering. It does **not** invent alternate pipeline stages or skip the document normalization prerequisite.

The implementation is suitable to declare **Stage 2 feature complete** (bug fixes and conformance only). It is **not** authorized to proceed to Stage 3 (RSM) until:

1. Stage 2.5 expands the LLT conformance suite to **25–30 behavioral cases**
2. Listed validation gaps below are closed or explicitly deferred via ADR
3. Hidden assumptions are documented or removed

---

## RFC-002 functional requirements

| ID | Requirement | Status | Evidence |
|----|-------------|--------|----------|
| FR-1 | Consume normalized RFC-001 document | ✅ Pass | `LltStage` input_type = `normalized_document`; compiler runs Stage 1 first |
| FR-2 | One LLT per document page | ✅ Pass | `pages[]` with per-page `root` |
| FR-3 | Stable `source_id` references | ✅ Pass | All nodes use document object `id` unchanged |
| FR-4 | Every element exactly once | ✅ Pass | `included_elements` set + `LAYOUT_ELEMENT_ORPHAN` check |
| FR-5 | Overlay elements not under flow containers | ✅ Pass | `LAYOUT_OVERLAY_IN_FLOW` at build time |
| FR-6 | Flow containers not under overlay containers | ✅ Pass | Nesting matrix + `LAYOUT_FLOW_IN_OVERLAY` |
| FR-7 | No coordinates/dimensions/transforms in LLT | ✅ Pass | Builder strips geometry; post-validator scans |
| FR-8 | Deterministic LLT | ✅ Pass | 42 tests; canonical JSON; `generated_at: null`; `stage_version: 2.0.0` |

---

## Layout invariants (LLAY-*)

| ID | Invariant | Status |
|----|-----------|--------|
| LLAY-1 | One root per page | ✅ |
| LLAY-2 | Single parent per node | ✅ (tree construction) |
| LLAY-3 | Each element once | ✅ |
| LLAY-4 | No container cycles | ✅ | RFC-001 VAL-006 (parent chain) + `LAYOUT_FLOW_CYCLE` (child-reference cycle at build) |
| LLAY-5 | Deterministic child ordering | ✅ |
| LLAY-6 | No geometry in LLT | ✅ |
| LLAY-7 | Immutable LLT output | ✅ |
| LLAY-8 | No renderer state | ✅ |
| LLAY-9 | No binding values | ✅ (participation copy only) |
| LLAY-10 | No document mutation | ✅ (tested) |

---

## RFC-002 §17 validation codes

| Code | Implemented | Notes |
|------|-------------|-------|
| `LAYOUT_INVALID_NESTING` | ✅ | Nesting matrix in `stages/llt/nesting.py` |
| `LAYOUT_OVERLAY_IN_FLOW` | ✅ | |
| `LAYOUT_FLOW_IN_OVERLAY` | ✅ | Overlay containers now traverse `child_container_ids` |
| `LAYOUT_FLOW_CYCLE` | ✅ | Build-time cycle detection via `visited_containers` |
| `LAYOUT_ELEMENT_DUPLICATE` | ✅ | Builder + post-validator (replaces `LLT-001` for duplicates) |
| `LAYOUT_ELEMENT_ORPHAN` | ✅ | |
| `LAYOUT_FLOW_SEQUENCE_MISMATCH` | ✅ | |
| `LAYOUT_OVERLAY_FLOW_CONFLICT` | ✅ | RFC-001 VAL-008 + LLT build re-check |
| `LAYOUT_CONTAINER_EMPTY` | ✅ | Warning when container has no children |
| `LAYOUT_GRID_UNPLACED_CHILD` | ✅ | When `cell_assignments` present |
| `LAYOUT_FLEX_NON_ITEM` | ⚠️ ADR-deferred | Post-validator guard for corrupted IR; builder assigns `flex_item` for valid documents |

---

## Implementation behaviors not specified by RFC-002

These are **implementation choices** that should be documented or aligned with spec examples:

| Behavior | Location | Risk | Recommendation |
|----------|----------|------|----------------|
| `manifest` envelope block | `ir_manifest.py` | Low — useful extension | Document in COMPILER_DEVELOPMENT_GUIDE ✅; not in RFC-002 §16.2 envelope |
| `overlay_layer` from `extensions.overlay_layer` only | `builder.py` | — | [ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md) ✅ |
| `overlay_scope` / `repeat_policy` only when declared in `extensions` | `builder.py` | — | ADR-017 ✅ |
| Default `sizing_mode` / `overflow` injected on elements | `builder.py` | Low | RFC §12 says MAY; differs from sparse spec examples |
| `LLT-*` error codes alongside `LAYOUT_*` | builder/validator | Low | Map to normative codes or document as implementation aliases |

---

## RFC-002 requirements not yet exercised by conformance

| Requirement | Gap |
|-------------|-----|
| Mixed layout (overlay + flex + grid in one page) | No dedicated `mixed-layout` case |
| RFC-002 example byte-match | Goldens include `manifest` + `stage_version`; spec examples do not |

Grid, flex, MyOPIP migration, and validation coverage are now exercised — see [conformance/spec-tests/](../../conformance/spec-tests/).

---

## Conformance suite status (Stage 2.5)

| Metric | Current | Target (Stage 2.5) |
|--------|---------|---------------------|
| LLT golden cases | 21 | 25–30 ✅ |
| Failure cases | 8 | 5+ ✅ |
| Behavioral taxonomy | ✅ | `document/`, `containers/`, `ordering/`, `migration/`, `validation/`, `regression/` |
| Case manifests | 29 | 1 per case ✅ |
| Real-world fixture corpus | ✅ | `conformance/fixtures/` (myopip, invoices, certificates, lab_reports) |

| Check | Result |
|-------|--------|
| Reads RSM / styles? | ✅ No |
| Reads geometry / coordinates for layout decisions? | ✅ No (ignores position/size) |
| Solves constraints? | ✅ No |
| Evaluates bindings? | ✅ No |
| Produces Render Model? | ✅ No |

**Pass** — Stage 2 does not depend on RFC-003+ for construction logic.

---

## Hidden assumptions → ADR candidates

| Assumption | Proposed action |
|------------|-----------------|
| Overlay layer naming from container `label` | ADR-017 or RFC-002 errata |
| Overlay `repeat_policy` constant | ADR or derive from element behavior |
| IR `manifest` fields beyond §16.2 | Documented in COMPILER_DEVELOPMENT_GUIDE |
| `generated_at: null` for determinism | ADR-017 canonical JSON / golden policy (planned) |

---

## Normalized document field audit

Audit question for every RFC-001 field: **Consumed by LLT? Passed through? Ignored intentionally? Deferred?**

### Top-level document

| Field | Disposition | Stage |
|-------|-------------|-------|
| `schema_version` | Consumed → manifest `source_schema` | 1/2 |
| `document_id` | Consumed → LLT envelope | 2 |
| `document_version` | Ignored intentionally | — (editor/history) |
| `metadata` | Ignored intentionally | — |
| `theme_ref` | Deferred | 3 RSM |
| `variables` | Deferred | 9 binding |
| `assets` | Ignored intentionally | 11 assets |
| `pages` | Consumed (id, order, root_container_id) | 2 |
| `containers` | Consumed (structure, kind, children, logical layout) | 2 |
| `elements` | Consumed (placement, participation, group_ref) | 2 |
| `groups` | Consumed (`group_ref` metadata only) | 2 |

### Page object

| Field | Disposition |
|-------|-------------|
| `id` | Consumed |
| `label` | Ignored intentionally |
| `layout.size` | Ignored intentionally → RFC-004 |
| `layout.margin` | Ignored intentionally → RFC-004 |
| `layout.coordinate_space` | Ignored intentionally → RFC-004 |
| `master_page_id` | Deferred → RFC-010 |
| `root_container_id` | Consumed |

### Container object

| Field | Disposition |
|-------|-------------|
| `id`, `page_id`, `parent_container_id` | Consumed (tree wiring) |
| `kind` | Consumed → `container_kind` |
| `child_container_ids`, `child_element_ids` | Consumed → child order |
| `flow_sequence` | Consumed → ordering |
| `layout.flow_direction`, `gap` | Consumed → logical fields |
| `layout.grid_definition`, `cell_assignments` | Consumed when present |
| `layout.flex_definition` | Consumed when present |
| `layout.position`, `size` | Ignored intentionally → RFC-004 |
| `extensions.overlay_layer` | Consumed (with label fallback — see ADR) |
| `label` | Consumed only for overlay_layer fallback |

### Element object

| Field | Disposition |
|-------|-------------|
| `id`, `page_id`, `container_id` | Consumed (membership) |
| `plugin_type` | Ignored intentionally → RFC-007/006 |
| `metadata` | Ignored intentionally |
| `layout.position`, `size`, `margin` | Ignored intentionally → RFC-004 |
| `layout.coordinate_space` | Ignored intentionally → RFC-004 |
| `layout.z_index` | Ignored intentionally → RFC-004/006 paint order |
| `layout.constraints` | Deferred → RFC-005 |
| `layout.sizing_mode`, `overflow` | Consumed when present (symbolic MAY fields) |
| `layout.flex_item` | Consumed when present |
| `style` | Deferred → RFC-003 |
| `behavior.layout_participation` | Consumed → copied to LLT |
| `behavior.*` (other) | Ignored intentionally |
| `binding` | Ignored intentionally → RFC-009 |
| `extensions` | Ignored intentionally (preserved in document) |

### Unaccounted fields

**None identified** — every normalized document field has an explicit disposition. Assumptions exist in *how* some fields map (overlay layer naming), not in silent omission.

---

## Conformance suite status (legacy table removed — see above)

---

## Dependencies on future RFCs

| Check | Result |
|-------|--------|
| Reads RSM / styles? | ✅ No |
| Reads geometry / coordinates for layout decisions? | ✅ No (ignores position/size) |
| Solves constraints? | ✅ No |
| Evaluates bindings? | ✅ No |
| Produces Render Model? | ✅ No |

**Pass** — Stage 2 does not depend on RFC-003+ for construction logic.

---

## Authorization decision

| Milestone | Decision |
|-----------|----------|
| **Stage 2 feature complete** | ✅ **Granted** |
| **Stage 2.5 conformance expansion** | ✅ **Complete** — 29 cases |
| **Stage 2 Frozen** | ✅ **2026-07-05** — tag `reference-interpreter-stage2` |
| **Stage 3 (RSM)** | 🚫 **Not started** — branch `stage3-rsm` after freeze tag |

Stage 3 mission when authorized: **attach appearance only** — annotate LLT nodes with resolved style references per RFC-003; no layout, geometry, typography metrics, or rendering inference.

---

## Recommended next actions (priority order)

1. ~~ADR for overlay layer naming and repeat policy~~ → [ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md) ✅
2. Promote real-world documents from `conformance/fixtures/` into `spec-tests/`
3. Stage 3: add document `style` reference passthrough, then one resolution feature at a time
4. Every future bug → conformance test in `regression/` first, then fix

---

## Related

- [COMPILER_DEVELOPMENT_GUIDE.md](./COMPILER_DEVELOPMENT_GUIDE.md)
- [RFC-002](../../specification/rfcs/RFC-002-layout-model/)
- [conformance/spec-tests/](../../conformance/spec-tests/)
