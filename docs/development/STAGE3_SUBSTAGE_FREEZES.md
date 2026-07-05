# Stage 3 — Sub-Stage Freeze Registry

> **Effective:** 2026-07-05  
> **Purpose:** Finer-grained rollback points within Stage 3 (RSM). Each sub-stage is independently releasable and frozen on acceptance.

Stage 3 is too large to treat as a single atomic unit. Sub-stage freezes preserve the same discipline that made Stage 2 successful.

---

## Registry

| Sub-stage | `stage_version` | Capability | Acceptance | Frozen |
|-----------|-----------------|------------|------------|:------:|
| **3.1** | `3.1.0` | RSM structure (one entry per LLT node) | [STAGE3_2 review](./STAGE3_2_ACCEPTANCE_REVIEW.md) §3.1 | 🔒 |
| **3.2** | `3.2.0` | Verbatim inline style copy | [STAGE3_2_ACCEPTANCE_REVIEW.md](./STAGE3_2_ACCEPTANCE_REVIEW.md) | 🔒 |
| **3.3** | `3.3.0` | Inherited property resolution | [STAGE3_3_ACCEPTANCE_REVIEW.md](./STAGE3_3_ACCEPTANCE_REVIEW.md) | 🔒 |
| **3.4** | `3.4.0` | Token resolution | [STAGE3_4_ACCEPTANCE_REVIEW.md](./STAGE3_4_ACCEPTANCE_REVIEW.md) | 🔒 |
| **3.5** | `3.5.0` | Style catalog + composition | [STAGE3_5_ACCEPTANCE_REVIEW.md](./STAGE3_5_ACCEPTANCE_REVIEW.md) | 🔒 |
| **3.6** | `3.6.0` | STYLE-* validation completion | [STAGE3_6_ACCEPTANCE_REVIEW.md](./STAGE3_6_ACCEPTANCE_REVIEW.md) | 🔒 |

🔒 = frozen — behavior fixed; changes require conformance test first and [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md) entry.

---

## What “frozen” means for a sub-stage

1. Golden IRs for that capability are stable in `conformance/spec-tests/`.
2. Acceptance review marked **Accepted**.
3. No new functionality in that sub-stage except bug fixes (regression test first).
4. Later sub-stages may not alter frozen behavior without ADR + compatibility note.

---

## Stage 3 full freeze (RFC-003 closure — 2026-07-05)

Stage 3 is **frozen**. See [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md).

1. **Stage 3 Frozen** — ✅ [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
2. Tag `reference-interpreter-stage3-rsm-frozen` — authorized at closure commit
3. [golden-rsm-v3/](../../conformance/golden-rsm-v3/) — ✅ 45 cases immutable
4. [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md) — COMPAT-001, COMPAT-002
5. **Stage 4.0** (empty RSMo shell) authorized — not full RFC-004

---

## Related

- [STAGE3_MICRO_MILESTONES.md](./STAGE3_MICRO_MILESTONES.md)
- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [MICRO_MILESTONE_REVIEW.md](./MICRO_MILESTONE_REVIEW.md)
