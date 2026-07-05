# Stage 2.5 Exit Criteria — LLT Conformance Release Candidate

> **Status:** Complete — **Stage 2 Frozen** (2026-07-05)  
> **ADR:** [ADR-017 Overlay Metadata Resolution Policy](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md)  
> **Tag:** `reference-interpreter-stage2`

---

## Three independent gates (must remain separate)

| Gate | Question | Artifact |
|------|----------|----------|
| **Specification** | What must the compiler do? | RFC-002, RFC-001 |
| **Implementation** | Does the code match the RFC? | [STAGE2_ACCEPTANCE_REVIEW.md](./STAGE2_ACCEPTANCE_REVIEW.md) |
| **Conformance** | Does output match golden IRs? | `conformance/spec-tests/` |

Never substitute passing tests for passing acceptance review, or vice versa.

---

## Exit checklist — required before Stage 3

| Requirement | Status |
|-------------|:------:|
| 25–30 LLT conformance cases (behavioral taxonomy) | ✅ 29 cases |
| All `LAYOUT_*` codes implemented **or** ADR-deferred | ✅ |
| [Acceptance review](./STAGE2_ACCEPTANCE_REVIEW.md) updated | ✅ |
| Zero undocumented implementation behavior | ✅ [ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md) |
| No Stage 3 code in the branch | ✅ at freeze tag |
| Golden tests pass (`pytest`) | ✅ |

> **Stage 2 Frozen** — 2026-07-05

From that point: Stage 2 changes require a **bug fix** (with conformance test first) or an **ADR**.

---

## Stage 3 authorization

Stage 3 development proceeds on branch `stage3-rsm`.

Stage 3 may **only** annotate with style references per RFC-003 — no layout, geometry, typography metrics, or rendering inference until explicitly authorized feature-by-feature.

Mission statement:

> **Attach appearance. Do not compute appearance.**

---

## Related

- [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
- [COMPILER_DEVELOPMENT_GUIDE.md](./COMPILER_DEVELOPMENT_GUIDE.md)
- [STAGE2_ACCEPTANCE_REVIEW.md](./STAGE2_ACCEPTANCE_REVIEW.md)
