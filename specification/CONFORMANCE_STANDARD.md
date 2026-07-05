# Conformance Standard

> **Status:** Normative  
> **Version:** 1.0.0  
> **Extends:** [CONFORMANCE.md](./CONFORMANCE.md)

This standard defines **how an implementation claims conformance** — not merely "tests passed." Third-party implementations advertise a **VDE Conformance Level** backed by required, recommended, and optional test classes.

---

## 1. Conformance levels

Levels are **cumulative**. Level N implies all requirements of Level N−1.

### Level 0 — Document schema

| Requirement | Test class |
|-------------|------------|
| RFC-001 validation | **Required** |
| Canonical normalization | **Required** |
| Golden normalized documents | **Required** |

**Corpus:** `conformance/spec-tests/document/`, `conformance/spec-tests/validation/` (VAL-* failures)

**Claim:** `VDE Conformance Level 0 — RFC-001`

---

### Level 1 — Logical layout (IR-1)

| Requirement | Test class |
|-------------|------------|
| Level 0 | **Required** |
| LLT golden byte match | **Required** |
| Contract: Document → LLT | **Required** |
| Frozen golden-v1 corpus | **Recommended** |

**Corpus:** `conformance/spec-tests/containers/`, `ordering/`, `migration/`, `golden-v1/`

**Claim:** `VDE Conformance Level 1 — RFC-001, RFC-002`

---

### Level 2 — Style model (IR-2)

| Requirement | Test class |
|-------------|------------|
| Level 1 | **Required** |
| RSM golden byte match | **Required** |
| Contract: LLT → RSM | **Required** |
| Diagnostic failure cases (STYLE-*, expect_failure) | **Required** |
| Frozen golden-rsm-v3 corpus | **Recommended** |

**Corpus:** `conformance/spec-tests/rsm/`, `golden-rsm-v3/`

**Claim:** `VDE Conformance Level 2 — RFC-001, RFC-002, RFC-003`

Reference interpreter v0.3.0 achieves **Level 2**.

---

### Level 3 — Spatial model (IR-3)

| Requirement | Test class |
|-------------|------------|
| Level 2 | **Required** |
| RSMo golden byte match | **Required** |
| Contract: LLT + RSM → RSMo | **Required** |

**Status:** Not yet defined — RFC-004 implementation pending.

**Claim:** `VDE Conformance Level 3 — RFC-001 … RFC-004`

---

### Level 4 — Constraints (IR-4)

Level 3 + RCM goldens + RFC-005.

---

### Level 5 — Render model (IR-5 / IR-6)

Level 4 + Render Model goldens + RFC-006.

---

## 2. Test classes

| Class | Meaning | Failure impact |
|-------|---------|----------------|
| **Required** | MUST pass for level claim | Claim invalid |
| **Recommended** | SHOULD pass; documented exceptions allowed with ADR | Claim valid with caveat |
| **Optional** | MAY pass; exercises edge cases, deferred features | Not advertised |

Manifest field: `"status": "required" | "recommended" | "optional" | "deferred"`

---

## 3. Case manifest schema

Every conformance case includes `manifest.json`:

```json
{
  "id": "document.minimal",
  "category": "document",
  "rfc": ["RFC-001", "RFC-002"],
  "purpose": "Human-readable description",
  "status": "required",
  "expected_ir": "LLT",
  "stages": {
    "normalized": "expected_normalized.json",
    "llt": "expected_llt.json"
  },
  "expect_failure": false,
  "expected_errors": [],
  "token_catalog": "token_catalog.json"
}
```

| Field | Purpose |
|-------|---------|
| `expect_failure` | When true, compile MUST fail |
| `expected_errors` | At least one code MUST appear (diagnostic conformance) |
| `status: deferred` | Excluded from level calculation |

---

## 4. Test types

| Type | Location | Compares |
|------|----------|----------|
| **Golden** | `conformance/spec-tests/`, frozen corpora | `canonical_bytes(actual) == canonical_bytes(expected)` |
| **Contract** | `tests/contracts/` (reference) / compliance kit | Cross-IR invariants |
| **Regression** | `conformance/regressions/` | Bug-specific; required after fix |

Golden comparison rules: [IR_SERIALIZATION.md](./IR_SERIALIZATION.md).

---

## 5. Pass criteria

An implementation **passes Level L** when:

1. Every **required** case for levels 0…L passes golden comparison (or expected failure with matching codes).
2. Contract tests for all stage transitions through L pass.
3. No **required** diagnostic code violates [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md) severity or freeze policy.

**Percentage scores** (e.g. "99.8%") MAY be reported as supplementary metrics but MUST NOT replace level claims.

---

## 6. Reporting format

Compliance runners SHOULD emit:

```
VDE Conformance Report
  Implementation: vde-rust 0.1.0
  Kit version: 1.0.0
  Date: 2026-07-05

  RFC-001  PASS  (Level 0)
  RFC-002  PASS  (Level 1)
  RFC-003  PASS  (Level 2)
  RFC-004  SKIP  (not implemented)

  Overall Level: 2
  Required cases:  120/120
  Recommended:     65/65
  Optional:         0/3
```

---

## 7. Reference Compliance Kit

Runnable verification bundle: [../reference-compliance-kit/](../reference-compliance-kit/).

Alternate implementations MUST NOT depend on Python — they consume the same JSON corpora and implement the same comparison rules locally.

---

## Related

- [CONFORMANCE.md](./CONFORMANCE.md)
- [IR_SERIALIZATION.md](./IR_SERIALIZATION.md)
- [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md)
- [../conformance/README.md](../conformance/README.md)
