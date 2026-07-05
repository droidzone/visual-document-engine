# Stage 3.6 Acceptance Review — Resolved Style Validation

> **Date:** 2026-07-05  
> **`stage_version`:** `3.6.0`  
> **Verdict:** **PASS — Accepted**

---

## Authorization

> Validate the fully resolved style model. Nothing else — no composition, inheritance, token resolution, theme lookup, or catalog lookup.

---

## Micro-milestone review

| # | Question | Answer |
|---|----------|:------:|
| 1 | Implemented exactly the planned capability? | ✅ |
| 2 | Avoided future capabilities? | ✅ (no repair, no new style behavior) |
| 3 | Conformance suite sufficient? | ✅ (7 validation cases + unit tests) |
| 4 | Structural vs semantic modules separate? | ✅ |
| 5 | Diagnostics deterministic? | ✅ |
| 6 | RSM never mutated? | ✅ |
| 7 | Can this micro-milestone be frozen? | ✅ |

---

## Rules verified

| Rule | Implementation |
|------|----------------|
| Validate, never repair | Invalid values reported as `STYLE_INVALID_VALUE`; no clamping |
| Consumes final RSM | `validate_resolved_rsm()` inspects completed RSM entries only |
| Separate validators | `validators/style/structural.py`, `validators/style/semantic.py` |
| Deterministic diagnostics | `validators/style/ordering.py` — node → path → code |
| No warning→error upgrades | `STYLE_UNKNOWN_TOKEN` remains build-time (3.4); unchanged |

---

## Deliverables

| Component | Path |
|-----------|------|
| Property schema | `validators/style/schema.py` |
| Structural validation | `validators/style/structural.py` |
| Semantic validation | `validators/style/semantic.py` |
| Deterministic ordering | `validators/style/ordering.py` |
| Stage entry point | `validators/style/__init__.py` |
| Public API | `validators/rsm_validator.py` |

---

## Implemented STYLE_* diagnostics (Stage 3.6)

| Code | Category | Conformance |
|------|----------|:-----------:|
| `STYLE-RSM-001`–`006` | Structural | Unit tests |
| `STYLE_UNKNOWN_PROPERTY` | Structural | ✅ valid + invalid |
| `STYLE_INVALID_VALUE` | Semantic | ✅ opacity, font size, font weight |
| `STYLE_UNRESOLVED_TOKEN` | Structural | ✅ unit test |

---

## Explicitly deferred (RFC-003 closure / ADR)

| Code | Reason |
|------|--------|
| `STYLE_INVALID_INHERITANCE` | Requires `plugin_type` not present on RSM entries |
| `STYLE_CIRCULAR_CATALOG_REF` | Catalog graph — enforced at build (3.5) |
| `STYLE_DUPLICATE_CATALOG_ID` | Catalog index — build (3.5) |
| `STYLE_UNKNOWN_CATALOG_REF` | Catalog lookup — build (3.5) |
| `STYLE_UNKNOWN_TOKEN` | Token resolution — build (3.4); severity ADR in 3.4 review |
| `STYLE_ILLEGAL_OVERRIDE` | RFC-007 plugin validators |
| `STYLE_CONFLICTING_LAYERS` | Warning-only; composition does not emit |
| `STYLE_CAPABILITY_REQUIRED` | RFC-008 renderer negotiation |
| `STYLE_ELEMENT_MISSING` | Covered by `STYLE-RSM-005` (LLT parity) |

---

## Conformance

`conformance/spec-tests/rsm/validation/` — 7 cases (1 valid, 6 invalid compile failures).

Unit tests: `tests/test_rsm_validation.py` (determinism, no mutation, unresolved token, STYLE-RSM-003).

---

## Next

**RFC-003 closure review** — specification completeness + implementation purity gates, then Stage 3 freeze.

---

## Related

- [STAGE3_6_VALIDATION.md](./STAGE3_6_VALIDATION.md)
- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
