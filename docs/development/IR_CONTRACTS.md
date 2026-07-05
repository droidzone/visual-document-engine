# IR Contracts — Cross-Stage Implementation Contract

> **Effective:** 2026-07-05  
> **Purpose:** Define referential integrity, identity preservation, and error ownership between compiler stages.  
> **Verification:** `implementations/reference-interpreter/tests/contracts/`

This document is the **implementation contract between stages**. It complements RFCs (what the spec requires) and golden tests (byte-exact output). Contract tests verify **relationships** between IRs.

---

## IR registry and freeze status

| IR | Name | Schema field | Version | Stage | Status |
|----|------|--------------|---------|-------|:------:|
| — | Normalized Document | `schema_version` | 1.0.0 | 1 | Stage frozen |
| **IR-1** | Logical Layout Tree (LLT) | `llt_version` | **1.0.0** | 2 | **🔒 IR frozen** |
| **IR-2** | Resolved Style Model (RSM) | `rsm_version` | **1.0.0** | 3 | **🔒 IR frozen** |
| IR-3 | Resolved Spatial Model (RSMo) | `rsmo_version` | — | 4 | Not started |

### IR freeze policy

An **IR freeze** locks the **external JSON interchange schema** for that IR version. Changes require:

1. **ADR** documenting schema change
2. **Golden migration** (new corpus directory, never overwrite)
3. **Compatibility note** in [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md)

This is distinct from **stage freezes** (behavior of a pipeline stage). IR freezes protect downstream consumers (editors, alternate compilers, renderers).

Frozen corpora: [golden-v1](../../conformance/golden-v1/) (IR-1), [golden-rsm-v3](../../conformance/golden-rsm-v3/) (IR-2). Historical archives: [conformance/archives/](../../conformance/archives/).

---

## One-time cross-layer audit (2026-07-05)

Referential integrity verified across **307 contract test cases** (frozen corpora + spec-tests).

| Invariant | Document → LLT | LLT → RSM |
|-----------|:--------------:|:---------:|
| Every downstream entry references valid upstream object | ✅ | ✅ |
| Entry count parity | elements + reachable containers = LLT nodes | LLT nodes = RSM entries |
| `document_id` preserved | ✅ | ✅ |
| `source_id` == document object `id` | ✅ | ✅ |
| Upstream IR not mutated by downstream stage | ✅ | ✅ |
| Normalization preserves object IDs | ✅ | — |

**Audit result:** PASS — no referential integrity violations in conformance corpus.

---

## Transition: Document → Normalized Document

| | |
|--|--|
| **Stage** | 1 (`DocumentStage`) |
| **RFC** | RFC-001 |
| **Consumes** | Raw document JSON (`schema_version`, `document_id`, pages, containers, elements, …) |
| **Produces** | Normalized document (canonical key order, NFC strings) |

### Guarantees

- `document_id`, container `id`, and element `id` values are **unchanged**
- Object counts (pages, containers, elements) are **unchanged**
- Output is deterministic canonical JSON

### Forbidden behaviors

- MUST NOT add/remove/rename document objects
- MUST NOT evaluate bindings or resolve assets
- MUST NOT mutate input document in place

### Identity preservation

| Field | Rule |
|-------|------|
| `document_id` | Bit-identical |
| `containers[].id` | Set preserved |
| `elements[].id` | Set preserved |

### Error ownership

| Category | Codes | Stage |
|----------|-------|-------|
| Structural validation | `VAL-*` | Document |

---

## Transition: Normalized Document → LLT (IR-1)

| | |
|--|--|
| **Stage** | 2 (`LltStage`) |
| **RFC** | RFC-002 |
| **Consumes** | Normalized document |
| **Produces** | LLT (`llt_version`, `document_id`, `pages[].root` tree) |

### Guarantees

- Every document **element** appears **exactly once** as an LLT node (`node_type: element`)
- Every **reachable container** (from page `root_container_id`) appears exactly once (`node_type: container`)
- LLT `source_id` equals document object `id`
- `document_id` copied to LLT root
- Orphan elements produce `LAYOUT_ELEMENT_ORPHAN` — no partial LLT
- LLT construction does **not** mutate normalized document

### Forbidden behaviors

- MUST NOT invent layout nodes not backed by document objects
- MUST NOT rename `source_id`
- MUST NOT infer overlay metadata not in document (ADR-017)
- MUST NOT embed style resolution

### Identity preservation

| Upstream | Downstream |
|----------|------------|
| `document_id` | `llt.document_id` |
| `containers[].id` | `node.source_id` where `node_type=container` |
| `elements[].id` | `node.source_id` where `node_type=element` |

### Error ownership

| Category | Codes | Stage |
|----------|-------|-------|
| Build failures | `LLT-*`, `LAYOUT_*` | LLT |
| Post-build validation | `LAYOUT_*` (validator) | LLT |

### Contract tests

`tests/contracts/test_document_to_llt.py`

---

## Transition: LLT → RSM (IR-2)

| | |
|--|--|
| **Stage** | 3 (`RsmStage`) |
| **RFC** | RFC-003 |
| **Consumes** | Normalized document + LLT (IR-1) |
| **Produces** | RSM (`rsm_version`, `document_id`, `entries[]`) |

### Guarantees

- `len(rsm.entries) == count_llt_nodes(llt)` — **exact parity**
- For every LLT node `(source_id, source_kind)` there is exactly one RSM entry with matching fields
- No RSM entry exists without a corresponding LLT node (`STYLE-RSM-006`)
- `document_id` matches LLT `document_id`
- RSM stage does **not** mutate LLT or normalized document
- Style resolution does **not** alter layout structure

### Forbidden behaviors

- MUST NOT create RSM entries for objects absent from LLT
- MUST NOT rename `source_id`
- MUST NOT embed layout geometry in `resolved_style`
- MUST NOT evaluate bindings

### Identity preservation

| Upstream (LLT) | Downstream (RSM) |
|----------------|------------------|
| `document_id` | `rsm.document_id` |
| `node.source_id` | `entry.source_id` |
| `node.node_type` | `entry.source_kind` |

### Error ownership

| Category | Codes | Stage |
|----------|-------|-------|
| Build (tokens, catalog) | `STYLE_UNKNOWN_TOKEN`, catalog codes | RSM build |
| Post-build validation | `STYLE-*`, `STYLE-RSM-*` | RSM validation (3.6) |

### Contract tests

`tests/contracts/test_llt_to_rsm.py`

---

## Transition: LLT + RSM → RSMo (IR-3) — planned

| | |
|--|--|
| **Stage** | 4.0 (authorized, not started) |
| **RFC** | RFC-004 |
| **Consumes** | LLT (IR-1) + RSM (IR-2) |
| **Produces** | Empty RSMo shell — structural entry per node, no spatial values |

Stage 4.0 contract will be appended when implemented. See [STAGE4_MICRO_MILESTONES.md](./STAGE4_MICRO_MILESTONES.md).

---

## Related

- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
- [implementation-manifest.json](../../implementation-manifest.json)
- [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md)
