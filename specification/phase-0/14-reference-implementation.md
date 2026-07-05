# Reference Implementation

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

VDE distinguishes three layers of "implementation." Conflating them causes premature optimization and untestable architecture.

---

## Three layers

```
Specification (RFC)
        ↓
Reference Implementation
        ↓
Production Implementation
```

| Layer | Purpose | Quality bar |
|-------|---------|-------------|
| **Specification** | Defines correct behaviour ([RFCs](../rfcs/README.md)) | Accepted, Verified, Frozen |
| **Reference Implementation** | Proves spec is implementable and testable | Correct, readable, minimal deps |
| **Production Implementation** | Optimized, integrated, shipped | Performance, UX, adapter polish |

---

## Reference implementation

The reference implementation EXISTS to demonstrate **correctness and clarity**, not production performance.

Characteristics:

- Lives in `packages/vde-core/` (or Phase 3 prototypes in `tools/`)
- Pure Python/JS matching RFC algorithms literally
- Exhaustive unit tests and golden fixtures
- No Django, Vue, or ReportLab in core reference path until renderer boundary
- MAY sacrifice performance for simplicity (documented in RFC)

Phase 3 tools are explicitly reference-grade:

- **ASCII renderer** — layout/render tree visualization
- **HTML viewer** — structural preview
- **Layout debugger** — pipeline snapshots

---

## Production implementation

The production implementation EXISTS for **performance, integrations, and usability**.

Characteristics:

- Same public API and observable behaviour as reference
- MAY add caching, incremental layout, native extensions
- MUST NOT change output without ADR + updated golden tests
- Adapters (Django, Vue) are production-layer only
- ReportLab renderer is production; ASCII renderer is reference

When reference and production diverge in **observable output**, production is wrong unless ADR documents intentional difference.

---

## Verification relationship

| Spec stage | Reference impl | Production impl |
|------------|----------------|-----------------|
| RFC Accepted | SHOULD exist as stub or Phase 3 prototype | MUST NOT ship |
| RFC Verified | MUST pass all spec tests | MAY begin |
| Spec Frozen | Reference frozen with spec | Iterates under [Compatibility Policy](./12-compatibility-policy.md) |

---

## Related

- [Specification Lifecycle](./13-specification-lifecycle.md)
- [Performance Philosophy](./11-performance-philosophy.md)
- [IMPLEMENTATION_ROADMAP](../../docs/IMPLEMENTATION_ROADMAP.md) — Phase 3 vs Phase 4 vs Phase 5
