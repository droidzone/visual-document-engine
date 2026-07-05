# Stage 3.4 Acceptance Review — Token Resolution

> **Date:** 2026-07-05  
> **Branch:** `stage3-rsm`  
> **RFC:** [RFC-003 §3.1, §15](../../specification/rfcs/RFC-003-style-model/)  
> **`stage_version`:** `3.4.0`  
> **Verdict:** **PASS — Accepted**

---

## Authorization

> Resolve style token references into concrete style values. Nothing else — not themes, catalogs, branding, or runtime overrides.

---

## Micro-milestone review

| # | Question | Answer |
|---|----------|:------:|
| 1 | Implemented exactly the planned capability? | ✅ |
| 2 | Avoided future capabilities? | ✅ |
| 3 | Conformance suite sufficient? | ✅ |
| 4 | Can this micro-milestone be frozen? | ✅ |

See [MICRO_MILESTONE_REVIEW.md](./MICRO_MILESTONE_REVIEW.md).

---

## Scope delivered

| In scope | Out of scope (explicit non-goals) |
|----------|-----------------------------------|
| Resolve `{ "token": "..." }` leaves to `{ "value": "..." }` | Theme document loading / `theme_ref` fetch |
| External token catalog (injected, never mutated) | Style catalog (§14) |
| Token alias chains (directed graph) | Engine defaults, composition layers 1–2, 5–6 |
| Cycle + unknown alias detection at catalog validate | Branding / runtime overrides |
| `STYLE_UNKNOWN_TOKEN` **error** (no silent fallback) | RFC-003 warning+fallback (stricter than spec) |
| `STYLE_UNUSED_TOKEN` warning | |
| Optional `token_provenance` debug (`--debug-token-provenance`) | Canonical IR provenance |

---

## Implementation

| Component | Path |
|-----------|------|
| Token catalog | `src/vde/tokens/catalog.py` |
| Style-tree resolver | `src/vde/stages/rsm/token_resolve.py` |
| Pipeline integration | `src/vde/stages/rsm/builder.py` |
| CLI | `vde compile --token-catalog <path>` |

**Resolver purity:** `Token Catalog + RSM (post-inheritance) → Resolved RSM`. Catalog is never mutated.

---

## Conformance

Location: `conformance/spec-tests/rsm/tokens/`

| Case | Status |
|------|:------:|
| single-token | ✅ |
| nested-token | ✅ |
| multiple-tokens | ✅ |
| override-after-token | ✅ |
| token-on-element | ✅ |
| token-on-container | ✅ |
| token-referencing-token | ✅ |
| unused-token (warning) | ✅ |
| unknown-token (error) | ✅ |
| token-cycle (error) | ✅ |
| broken-token-alias (error) | ✅ |

Default catalog fixture: `conformance/fixtures/token-catalogs/default.json`

---

## Sub-stage freeze

🔒 **Frozen** as of 2026-07-05 — see [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md).

---

## After 3.4 — RFC-003 Closure Review

Stage 3.4 completes the **token resolution micro-milestone**. RFC-003 is **not** fully complete.

Perform [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md) before **Stage 3 freeze**.

---

## Next

RFC-003 closure review → remaining capabilities (catalog, full composition, validation) → Stage 3 freeze.

---

## Related

- [STAGE3_3_ACCEPTANCE_REVIEW.md](./STAGE3_3_ACCEPTANCE_REVIEW.md)
- [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md)
- [conformance/regressions/README.md](../../conformance/regressions/README.md)
