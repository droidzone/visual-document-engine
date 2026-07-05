# VDE Implementation Status

> **Last updated:** 2026-07-05  
> One-page view of reference interpreter maturity. Detail lives in linked acceptance reviews and conformance suites.

| Stage | RFC | Implementation | Conformance | Status |
|-------|-----|:--------------:|:-----------:|--------|
| Document | [RFC-001](../../specification/rfcs/RFC-001-document-schema/) | ✅ | ✅ | **Frozen** |
| LLT | [RFC-002](../../specification/rfcs/RFC-002-layout-model/) | ✅ | ✅ (29 cases) | **Frozen** |
| RSM | [RFC-003](../../specification/rfcs/RFC-003-style-model/) | ⏳ Bootstrap | ⏳ | In progress (`stage3-rsm`) |
| RSMo | [RFC-004](../../specification/rfcs/RFC-004-spatial-model/) | ⏳ | ⏳ | Not started |
| RCM | [RFC-005](../../specification/rfcs/RFC-005-constraint-model/) | ⏳ | ⏳ | Not started |
| RGM | RFC-006 (partial) | ⏳ | ⏳ | Not started |
| RM | [RFC-006](../../specification/rfcs/RFC-006-render-model/) | ⏳ | ⏳ | Not started |

---

## Gates

| Gate | Artifact |
|------|----------|
| Specification | RFCs in `specification/rfcs/` |
| Implementation | `docs/development/STAGE*_ACCEPTANCE_REVIEW.md` |
| Conformance | `conformance/spec-tests/` + `pytest` |

---

## Tags

| Tag | Meaning |
|-----|---------|
| `reference-interpreter-stage2` | Stage 2 LLT frozen ([ADR-017](../../specification/phase-0/adr/ADR-017-overlay-metadata-resolution-policy.md)) |

---

## Related

- [COMPILER_DEVELOPMENT_GUIDE.md](./COMPILER_DEVELOPMENT_GUIDE.md)
- [STAGE2_ACCEPTANCE_REVIEW.md](./STAGE2_ACCEPTANCE_REVIEW.md)
- [STAGE2_5_EXIT_CRITERIA.md](./STAGE2_5_EXIT_CRITERIA.md)
- [conformance/README.md](../../conformance/README.md)
