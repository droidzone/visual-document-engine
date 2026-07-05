# VDE Implementation Status

> **Live dashboard** — not a roadmap. Updated when a stage ships or freezes.  
> **Last updated:** 2026-07-05 (RFC-003 closure)

| Stage | Spec | Code | Conformance | Frozen |
|-------|:----:|:----:|:-----------:|:------:|
| Document | ✅ | ✅ | ✅ | ✅ |
| LLT | ✅ | ✅ | ✅ (29 + [golden-v1](../../conformance/golden-v1/)) | ✅ |
| RSM | ✅ | ✅ | ✅ (45 + [golden-rsm-v3](../../conformance/golden-rsm-v3/)) | ✅ |
| RSMo | ✅ | ❌ | ❌ | ❌ **Stage 4.0 authorized only** |
| RCM | ✅ | ❌ | ❌ | ❌ |
| RGM | ✅ | ❌ | ❌ | ❌ |
| RM | ✅ | ❌ | ❌ | ❌ |

**Legend:** ✅ complete / frozen · 🟡 in progress · ❌ not started · 🔒 sub-stage frozen

---

## Current focus

> **Milestone 0.3.1 complete** — Implementation Standardization. Stage 4.0 is next (authorized, not started).

| Work | Status |
|------|:------:|
| RFC-003 closure + Stage 3 freeze | ✅ |
| IR cross-layer audit + contracts | ✅ |
| Reference Interpreter **v0.3.0** | ✅ tagged |
| **Milestone 0.3.1** — Implementation Standards | ✅ |
| Reference Compliance Kit v1.0.0 | ✅ scaffold |
| Stage 4.0 empty RSMo | ⏳ **Authorized** — [plan](./STAGE4_MICRO_MILESTONES.md) |
| Stage 4.1+ spatial semantics | ❌ **Not authorized** |

---

## Specification compliance

See [SPECIFICATION_COMPLIANCE.md](./SPECIFICATION_COMPLIANCE.md).

| RFC | Rollup |
|-----|:------:|
| RFC-001 | 100% |
| RFC-002 | 100% |
| RFC-003 | 100% |
| RFC-004–006 | 0% |

Machine-readable: [implementation-manifest.json](../../implementation-manifest.json)

---

## Four assets

| Asset | Location |
|-------|----------|
| Specification | `specification/rfcs/` |
| Reference interpreter | `implementations/reference-interpreter/` |
| Conformance suite | `conformance/spec-tests/`, [golden-v1](../../conformance/golden-v1/), [golden-rsm-v3](../../conformance/golden-rsm-v3/) |
| **Compatibility notes** | [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md) |

---

## Release tags

| Tag | Milestone |
|-----|-----------|
| `reference-interpreter-stage2` | Stage 2 LLT frozen |
| `reference-interpreter-stage3-rsm-frozen` | Stage 3 RSM + **v0.3.0** release |

---

## Related

- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
- [STAGE3_6_ACCEPTANCE_REVIEW.md](./STAGE3_6_ACCEPTANCE_REVIEW.md)
