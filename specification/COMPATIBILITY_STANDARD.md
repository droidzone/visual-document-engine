# Compatibility Standard

> **Status:** Normative  
> **Version:** 1.0.0  
> **Extends:** [phase-0/12-compatibility-policy.md](./phase-0/12-compatibility-policy.md), [COMPATIBILITY_NOTES.md](../docs/development/COMPATIBILITY_NOTES.md)

This standard defines **semver impact** for changes to IRs, goldens, diagnostics, and implementations — so contributors and alternate implementations can predict breakage.

---

## 1. Change classification

| Change type | Semver impact | Golden impact | Required artifacts |
|-------------|:-------------:|:-------------:|-------------------|
| IR schema field removed or retyped | **Major** (IR) | New corpus directory | ADR, COMPAT note, migration guide |
| IR schema field added (optional) | **Minor** (IR) | Living spec-tests update | COMPAT note if goldens change |
| Golden-only update (same schema, behaviour fix) | **Minor** (interpreter) | Regenerate spec-tests | COMPAT note, regression test |
| Diagnostic code meaning change | **Major** (diagnostics) | Failure manifests update | ADR, COMPAT note |
| New diagnostic code | **Minor** | New failure cases | Manifest entry |
| Diagnostic code freeze violation | **Major** | — | ADR (required) |
| `compiler_version` only | **Patch** | Exclude from golden compare | COMPAT note if policy changes |
| Documentation / standards only | **Patch** | None | — |
| Internal algorithm change (same IR bytes) | **Patch** | None | — |

---

## 2. IR compatibility

| Transition | Compatible when |
|------------|-----------------|
| Stage N → N+1 (same IR schema) | Old documents produce same or **superset** IR; additive only = ✅ |
| Stage N → N+1 (behaviour change) | Goldens regenerated + COMPAT note = ❌ for byte match |
| IR schema major bump | Old goldens invalid; new directory required |

Stage 3 history (reference):

| Transition | Compatible |
|------------|:----------:|
| 3.1 → 3.2 | ✅ |
| 3.2 → 3.3 | ✅ |
| 3.3 → 3.4 | ✅ |
| 3.4 → 3.5 | ❌ (composition) |
| 3.5 → 3.6 | ✅ |

---

## 3. Diagnostic compatibility

Frozen codes ([DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md) §7) MUST NOT:

- Change severity (`warning` → `error`) without ADR
- Change meaning for the same trigger condition
- Be renamed without deprecation period

New implementations MAY be **stricter** than RFC if documented (ADR-018 pattern).

---

## 4. Golden corpus immutability

| Rule | Requirement |
|------|-------------|
| Frozen corpora | MUST NOT be edited in place |
| Fix after freeze | New directory + archive copy |
| Archives | `conformance/archives/vX.Y/` — read-only snapshots |

---

## 5. Compatibility note format

Every intentional breaking change MUST add an entry to [COMPATIBILITY_NOTES.md](../docs/development/COMPATIBILITY_NOTES.md):

```
COMPAT-NNN — Title
  Date, Stage, Specification reference
  Backward compatible: Yes/No
  Golden files changed: list
  Why: one paragraph
  Impact: who is affected
```

---

## 6. Alternate implementations

Third-party compilers claiming conformance MUST:

1. Document any **documented deviation** (ADR equivalent) from reference diagnostics or deferred RFC behaviour.
2. Not claim byte-identical goldens if exclusions differ from [IR_SERIALIZATION.md](./IR_SERIALIZATION.md) §7.
3. Publish their own compatibility notes when they diverge from reference after a level claim.

---

## 7. What is NOT a compatibility concern

| Change | Reason |
|--------|--------|
| Internal Python module refactor | No IR byte change |
| Performance optimization | Algorithms not frozen — contracts are |
| Test-only additions | No production behaviour change |

**Freeze contracts, not algorithms** (per architecture review guidance).

---

## Related

- [VERSIONING_STANDARD.md](./VERSIONING_STANDARD.md)
- [IR_SERIALIZATION.md](./IR_SERIALIZATION.md)
- [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md)
