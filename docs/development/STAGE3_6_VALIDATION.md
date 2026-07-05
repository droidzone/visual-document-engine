# Stage 3.6 — STYLE-* Validation Completion

> **Status:** ✅ **Complete** — [acceptance review](./STAGE3_6_ACCEPTANCE_REVIEW.md)  
> **`stage_version`:** `3.6.0`  
> **Prerequisite:** Stage 3.5 composition 🔒

---

## Authorization

> Validate the fully resolved style model only — structural and semantic rules on completed RSM output.

---

## Validation categories

### Structural validation (`validators/style/structural.py`)

| Code | Condition |
|------|-----------|
| `STYLE_UNKNOWN_PROPERTY` | Property key not in schema or forbidden geometry key |
| `STYLE_UNRESOLVED_TOKEN` | `{token: …}` leaf remaining in `resolved_style` |
| `STYLE_INVALID_VALUE` | Style leaf missing both `value` and `token` |
| RSM structural (`STYLE-RSM-*`) | IR shape, duplicate entries, LLT parity |

### Semantic validation (`validators/style/semantic.py`)

| Code | Condition |
|------|-----------|
| `STYLE_INVALID_VALUE` | Opacity outside [0,1]; non-positive `pt` font size; invalid font weight |

Diagnostics include `validation_category` (`structural` | `semantic`) in `location`.

Deterministic order: `validators/style/ordering.py` (node id → path → code).

---

## Out of scope (by design)

| Area | Where handled |
|------|---------------|
| Token catalog lookup | Stage 3.4 build |
| Style catalog graph | Stage 3.5 build |
| Composition / inheritance | Stages 3.3–3.5 |
| Theme lookup | Deferred — Theme RFC |
| Value repair / clamping | **Never** — report only |

---

## Conformance

`conformance/spec-tests/rsm/validation/` — every implemented rule has valid + invalid coverage (or unit test for RSM-only fixtures).

---

## Related

- [RFC-003 §16](../../specification/rfcs/RFC-003-style-model/)
- [STAGE3_6_ACCEPTANCE_REVIEW.md](./STAGE3_6_ACCEPTANCE_REVIEW.md)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
