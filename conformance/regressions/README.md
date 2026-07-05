# Regression Conformance Corpus

> **Location:** `conformance/regressions/`  
> **Purpose:** Real bugs discovered during development — not specification examples.

Unlike `spec-tests/` (normative behavior) and `golden-v1/` (frozen historical reference), the regression corpus records **implementation defects** that must never reappear.

---

## Rules

1. Every regression case MUST reference:
   - **Issue** — tracker ID or internal issue number
   - **ADR** — if the fix depends on an architectural decision (optional but encouraged)
   - **Date introduced** — when the bug was first observed
   - **Date fixed** — when the regression test landed

2. Regressions are **append-only**. Never delete or rewrite a regression case; add a new case if behavior legitimately changes via ADR.

3. Regression tests validate **specification-correct behavior**, not implementation quirks. If the bug was caused by deviating from the RFC, the test must assert RFC behavior.

---

## Case layout

```
conformance/regressions/
  REG-001-overlay-inference/
    manifest.json       ← metadata (issue, dates, ADR)
    source.json
    expected_llt.json   ← or expected_rsm.json as applicable
```

### manifest.json fields

| Field | Required | Description |
|-------|----------|-------------|
| `id` | MUST | Stable regression ID (`REG-NNN-slug`) |
| `issue` | MUST | Issue reference |
| `adr` | MAY | ADR path or ID |
| `date_introduced` | MUST | ISO date |
| `date_fixed` | MUST | ISO date |
| `purpose` | MUST | One-line description of the bug |

---

## Current corpus

| ID | Issue | Fixed | Summary |
|----|-------|-------|---------|
| *(empty — add cases as bugs are fixed)* | | | |

---

## Related

- [CONFORMANCE.md](../../specification/CONFORMANCE.md)
- [COMPILER_DEVELOPMENT_GUIDE.md](./COMPILER_DEVELOPMENT_GUIDE.md) — Rule 9: bug → test first
