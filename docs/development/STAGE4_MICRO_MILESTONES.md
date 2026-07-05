# Stage 4 — Resolved Spatial Model (RSMo)

> **RFC:** [RFC-004](../../specification/rfcs/RFC-004-geometry-engine/)  
> **Prerequisite:** IR contracts frozen ([IR_CONTRACTS.md](./IR_CONTRACTS.md)), Stage 3 frozen  
> **Status:** Stage 4.0 **authorized** — **not started**

Stage 4 follows the same micro-milestone cadence as Stage 3. **No Stage 4 code exists yet.**

---

## Authorization gate

Stage 4.0 may begin only after:

1. ✅ RFC-003 closure (PASS)
2. ✅ Stage 3 freeze + `golden-rsm-v3`
3. ✅ IR Consistency Audit + [IR_CONTRACTS.md](./IR_CONTRACTS.md)
4. ✅ IR-1 and IR-2 schema freezes documented
5. ✅ Reference Interpreter v0.3.0 release snapshot
6. ✅ **Milestone 0.3.1** — [Implementation Standards](../../specification/IMPLEMENTATION_STANDARDS.md) + [Reference Compliance Kit](../../reference-compliance-kit/)

---

## Micro-milestones (proposed)

| Stage | `stage_version` | Mission | RFC-004 scope |
|-------|-----------------|---------|---------------|
| **4.0** | `4.0.0` | **Empty RSMo shell** — one entry per `(LLT node, RSM entry)`; `{}` spatial payload | Structure only |
| 4.1 | `4.1.0` | Coordinate spaces | § coordinate model |
| 4.2 | `4.2.0` | Rectangle model | § bounding boxes |
| 4.3 | `4.3.0` | Transform model | § transforms |
| 4.4 | `4.4.0` | Spatial inheritance | § inherited geometry |
| 4.5 | `4.5.0` | Clipping | § clip regions |
| 4.6 | `4.6.0` | Spatial validation | § validation codes |
| **Closure** | — | RFC-004 freeze | Full audit |

Each sub-stage: specification → implementation → acceptance review → conformance → freeze.

---

## Stage 4.0 mission (authorized)

```
LLT (IR-1) + RSM (IR-2)
        ↓
Empty RSMo (IR-3 shell)
```

**Answers:** "Where will spatial information live?"

**Does NOT answer:** coordinates, transforms, rectangles, clipping, or any computed geometry.

```
LLT node  →  RSMo entry  →  { }
```

Same pattern as Stage 3.1 (RSM structure without style semantics).

### Stage 4.0 in scope

- RSMo root schema (`rsmo_version`, `document_id`, `entries`)
- One RSMo entry per LLT node (referential integrity with IR-1 + IR-2)
- Empty spatial payload per entry
- IR manifest header
- Contract tests: `test_llt_rsm_to_rsmo.py`
- Conformance: `conformance/spec-tests/rsmo/structure/`

### Stage 4.0 out of scope

- Coordinate assignment
- Transform composition
- Layout measurement
- Text shaping / line breaking
- RSM or LLT mutation

---

## Pipeline position

```
Document → LLT (IR-1) ──┐
                        ├──→ RSMo (IR-3) → …
         RSM (IR-2) ────┘
```

LLT and RSM remain parallel through Stage 3. Stage 4.0 joins them without retroactive changes to frozen IRs.

---

## Related

- [IR_CONTRACTS.md](./IR_CONTRACTS.md)
- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
- [implementation-manifest.json](../../implementation-manifest.json)
