# Specification Compliance — Reference Interpreter

> **Live metric** — updated when a stage ships or an acceptance review closes.  
> **Last updated:** 2026-07-05 (RFC-003 closure)

Specification compliance measures how much of each **RFC** the reference interpreter implements correctly — independent of stage labels.

```
Specification → Reference Interpreter → Golden IR → Renderer
                     ↑
              Capability status
```

Percentages are derived from the capability table below — not from test pass rate alone.

---

## RFC capability matrix

| RFC | Capability | Status |
|-----|------------|:------:|
| RFC-001 | Document schema | ✅ |
| RFC-002 | Logical layout (LLT) | ✅ |
| RFC-003 | Structure | ✅ |
| RFC-003 | Verbatim copy | ✅ |
| RFC-003 | Inheritance | ✅ |
| RFC-003 | Token resolution | ✅ |
| RFC-003 | Composition (§12 subset) | ✅ |
| RFC-003 | Style catalog | ✅ |
| RFC-003 | Validation (STYLE-*) | ✅ |
| RFC-003 | Deferred layers (theme, plugin, engine default) | 📋 ADR-018 |
| RFC-004 | Spatial model (RSMo) | ❌ |
| RFC-005 | Constraints (RCM) | ❌ |
| RFC-006 | Render model (RM) | ❌ |

**RFC-003 weighted compliance:** **100%** (in-scope requirements implemented or explicitly deferred per [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md))

**Overall interpreter compliance:** ~50%

---

## RFC summary (rollup)

| RFC | Domain | Rollup | Basis |
|-----|--------|:------:|-------|
| [RFC-001](../specification/rfcs/RFC-001-document-schema/) | Document schema | **100%** | Stage 1 frozen |
| [RFC-002](../specification/rfcs/RFC-002-layout-model/) | Logical layout (LLT) | **100%** | Stage 2 frozen |
| [RFC-003](../specification/rfcs/RFC-003-style-model/) | Style model (RSM) | **100%** | Stage 3 frozen — [closure review](./RFC003_CLOSURE_REVIEW.md) |
| [RFC-004–006](../specification/rfcs/) | Later pipeline stages | **0%** | Not started |

---

## Four gates

| Gate | Question |
|------|----------|
| **Specification** | What must the compiler do? (RFCs) |
| **Implementation** | Does the code match the RFC? (acceptance reviews) |
| **Conformance** | Does output match golden IRs? (pytest) |
| **Compliance** | Which RFC capabilities are implemented? (this document) |

---

## Compatibility contract

1. **Frozen stages** remain byte-stable except for bug fixes (with conformance tests first).
2. **Golden-v1** is immutable historical reference for LLT.
3. **Golden-rsm-v3** is immutable historical reference for RSM.
4. **Each stage is releasable independently** — Stage 2 usable while Stage 3 evolves.
5. **Regressions corpus** (`conformance/regressions/`) tracks real bugs separately from spec-tests.
6. **Compatibility notes** ([COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md)) record intentional golden IR changes.

---

## Related

- [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
- [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md)
- [implementation-manifest.json](../../implementation-manifest.json)
