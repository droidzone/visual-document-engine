# ADR-017: Overlay Metadata Resolution Policy

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Deciders** | Reference interpreter maintainers |
| **Supersedes** | — |
| **Superseded by** | — |

> Resolves undocumented Stage 2 overlay behavior identified in the Stage 2 acceptance review. Unblocks **Stage 2 Frozen**.

---

## Context

Stage 2 (LLT) construction must map RFC-001 **overlay** containers to RFC-002 LLT overlay fields (`overlay_layer`, `overlay_scope`, `repeat_policy`). Two implementation behaviors were undocumented:

1. **`overlay_layer` derived from container `label`** when `extensions.overlay_layer` was absent.
2. **`repeat_policy: "per_page"` and `overlay_scope: "page"` hardcoded** on every overlay container.

Both answer the same architectural question:

> **How does a document that omits overlay metadata become a complete LLT?**

The reference interpreter principle **stages annotate — they don't invent** forbids deriving layout semantics from display labels or implicit defaults not present in the normalized document.

RFC-002 marks `overlay_layer`, `overlay_scope`, and `repeat_policy` as **MAY** on LLT container nodes — they are optional interchange fields, not required for a valid LLT.

---

## Decision

**Option A — the compiler MUST NOT infer overlay metadata.**

Stage 2 (LLT) MUST copy overlay metadata to LLT **only** when the normalized document explicitly declares it:

| LLT field | Source (when present) |
|-----------|------------------------|
| `overlay_layer` | `container.extensions.overlay_layer` (string) |
| `overlay_scope` | `container.extensions.overlay_scope` (string) |
| `repeat_policy` | `container.extensions.repeat_policy` (string) |

If the source document omits these fields, the LLT overlay container node MUST NOT include them. Stage 2 MUST NOT:

- Derive `overlay_layer` from `label` or any other display field.
- Inject default `overlay_scope` or `repeat_policy` values.

Documents that require overlay layer or repeat semantics MUST declare them in `extensions` (or a future RFC-001 normalization default per Option B).

This ADR applies to the **reference interpreter** and is recommended for all conforming compilers.

---

## Alternatives

| Alternative | Pros | Cons | Why not chosen |
|-------------|------|------|----------------|
| **A — No inference (chosen)** | Deterministic; language-independent; no hidden heuristics; easier migration | Documents must declare overlay metadata explicitly | Aligns with “annotate, don’t invent” |
| **B — RFC-001 normalization injects defaults** | Stage purity; clear ownership | Requires RFC-001 amendment against frozen spec | Deferred; can adopt later via ADR + RFC errata |
| **C — Keep Stage 2 inference** | Convenient for sparse fixtures | Label heuristics become de facto spec; non-deterministic across locales | Rejected |

---

## Consequences

### Positive

- Stage 2 reference interpreter is **more restrictive than ambiguous spec silence** — it never adds fields the document did not supply.
- Golden LLT tests document exactly what the document declared.
- Overlay behavior is explicit in source JSON, auditable in conformance fixtures.

### Negative

- Conformance fixtures that relied on label inference must set `extensions.overlay_layer` explicitly (already true in the Stage 2.5 suite).
- RFC-002 examples that show `overlay_scope` / `repeat_policy` without RFC-001 source fields are **illustrative**; reference output omits them unless extensions declare them.

### Neutral

- RFC-004 (RSMo) and pagination (RFC-010) may later consume overlay repeat semantics from document or LLT fields; this ADR does not define those defaults.

---

## References

- [Engineering Principles](../00-engineering-principles.md)
- [RFC-002 Layout Model §16](../../rfcs/RFC-002-layout-model/README.md)
- [STAGE2_ACCEPTANCE_REVIEW.md](../../../docs/development/STAGE2_ACCEPTANCE_REVIEW.md)
- [COMPILER_DEVELOPMENT_GUIDE.md](../../../docs/development/COMPILER_DEVELOPMENT_GUIDE.md)
- Related: ADR-004 (immutable transformations), ADR-014 (reference interpreter)
