# Compatibility Notes

> **Live document** — append-only history of intentional golden IR and behavior changes.  
> **Purpose:** Explain *why* the compiler behaves as it does when conformance output changes.

The specification, reference interpreter, and conformance suite are three independent gates. When they diverge intentionally, this document records the bridge.

---

## When to add an entry

Add a compatibility note whenever:

- A golden IR in `conformance/spec-tests/` or a frozen corpus changes intentionally
- Sub-stage or stage freeze boundary behavior is clarified
- The reference interpreter becomes **more restrictive** than a prior release
- An ADR changes expected compiler output

Do **not** add entries for bug fixes that restored spec-correct behavior (use `conformance/regressions/` instead).

---

## Stage 3 sub-stage compatibility history

| Change | Compatible | Notes |
|--------|:----------:|-------|
| Stage 3.1 → 3.2 | ✅ | Verbatim copy added; empty styles unchanged |
| 3.2 → 3.3 | ✅ | Inheritance additive; documents without container style unchanged |
| 3.3 → 3.4 | ✅ | Token resolution additive when catalog supplied |
| 3.4 → 3.5 | ❌ | Golden update — composition replaces copy-only merge |
| 3.5 → 3.6 | ✅ | Validation post-build only; passing RSM output unchanged |

---

## Entry template

```markdown
### COMPAT-NNN — Short title

| Field | Value |
|-------|-------|
| **Date** | YYYY-MM-DD |
| **Sub-stage / Stage** | e.g. 3.4, Stage 3 freeze |
| **Specification** | RFC-003 §N, ADR-NNN |
| **Backward compatible** | Yes / No |
| **Golden files changed** | `path/to/expected_*.json`, … |

**Why:** One paragraph — what changed and which normative source requires it.

**Impact:** Who is affected (renderers, editors, alternate compilers).
```

---

## Entries

### COMPAT-001 — Stage 3.5 composition golden refresh

| Field | Value |
|-------|-------|
| **Date** | 2026-07-05 |
| **Sub-stage / Stage** | 3.5 |
| **Specification** | RFC-003 §12, [STAGE3_5_COMPOSITION.md](./STAGE3_5_COMPOSITION.md) |
| **Backward compatible** | No |
| **Golden files changed** | All `conformance/spec-tests/rsm/**/expected_rsm.json` |

**Why:** Stage 3.5 introduced catalog → inherited → inline composition. Prior 3.4 goldens reflected copy/inheritance/token only; resolved styles changed when catalog or multi-layer merge applied.

**Impact:** Any consumer pinning pre-3.5 RSM goldens must regenerate. Frozen corpus is `golden-rsm-v3/` at Stage 3 freeze only.

---

### COMPAT-002 — Stage 3 freeze (`golden-rsm-v3`)

| Field | Value |
|-------|-------|
| **Date** | 2026-07-05 |
| **Sub-stage / Stage** | Stage 3 freeze |
| **Specification** | RFC-003, [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md) |
| **Backward compatible** | N/A (new immutable corpus) |
| **Golden files changed** | `conformance/golden-rsm-v3/` created |

**Why:** RFC-003 closure passed. RSM conformance snapshot copied to immutable `golden-rsm-v3/` (45 active cases, `stage_version` 3.6.0).

**Impact:** Stage 3 RSM behavior is fixed at tag `reference-interpreter-stage3-rsm-frozen`. Future RSM changes require new golden directory + compatibility note.

---

### COMPAT-003 — v0.3.0 golden-v1 verification policy

| Field | Value |
|-------|-------|
| **Date** | 2026-07-05 |
| **Sub-stage / Stage** | v0.3.0 release |
| **Specification** | [IR_CONTRACTS.md](./IR_CONTRACTS.md) — manifest release metadata |
| **Backward compatible** | Yes (IR semantics unchanged) |
| **Golden files changed** | None — `golden-v1/` remains immutable |

**Why:** Reference Interpreter v0.3.0 bumps `manifest.compiler_version`. Frozen `golden-v1` (v0.2) retains `0.1.0`. Golden verification excludes `compiler_version` from byte comparison — IR content unchanged.

**Impact:** `test_golden_v1.py`, `test_golden_rsm_v3.py`, `test_stage2_llt.py`, and `test_rsm_conformance.py` use `golden_ir_equal()`. Archive `conformance/archives/v0.2/golden-v1/` preserves byte-exact v0.2 snapshot.

---

### COMPAT-004 — v0.3.1 patch release (standards only)

| Field | Value |
|-------|-------|
| **Date** | 2026-07-05 |
| **Sub-stage / Stage** | v0.3.1 — Implementation Standardization |
| **Specification** | [IMPLEMENTATION_STANDARDS.md](../specification/IMPLEMENTATION_STANDARDS.md) |
| **Backward compatible** | Yes |
| **Golden files changed** | None |

**Why:** Milestone 0.3.1 adds language-neutral implementation standards and Reference Compliance Kit. `compiler_version` bumps to `0.3.1`; IR bytes unchanged per COMPAT-003 policy.

**Impact:** No golden regeneration required. Conformance comparison excludes `manifest.compiler_version`.

---

## Related

- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
- [SPECIFICATION_COMPLIANCE.md](./SPECIFICATION_COMPLIANCE.md)
- [conformance/regressions/README.md](../../conformance/regressions/README.md)
