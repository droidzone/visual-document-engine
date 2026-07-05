# ADR-018: RFC-003 Reference Interpreter Scope & Strict Token Policy

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Deciders** | Reference interpreter maintainers |
| **Supersedes** | — |
| **Superseded by** | — |

> Documents intentional subset and stricter-than-spec behaviors for Stage 3 (RSM). Unblocks **RFC-003 closure** and **Stage 3 freeze**.

---

## Context

RFC-003 defines the full logical style model including nine composition layers (§12), theme interaction (§15), plugin defaults (RFC-007), and eleven `STYLE_*` validation codes (§16). The reference interpreter implements Stage 3 as micro-milestones 3.1–3.6.

Several normative requirements are **out of scope** for the reference interpreter at Stage 3 freeze, and one validation rule is **stricter** than RFC-003 §16.

Without explicit ADR coverage, these appear as implementation leaks or specification gaps during closure review.

---

## Decision

### 1. Composition layer subset (RFC-003 §12)

The reference interpreter implements merge layers **catalog → inherited → inline → token pass** only (`precedence.py`).

| Layer | Disposition | Owner |
|-------|-------------|-------|
| Engine default | **Deferred** | Future Stage 3.x or ADR when defaults catalog exists |
| Theme style | **Deferred** | Future Theme RFC |
| Page style | **Deferred** | Future Stage 3.x or RFC-001 extension |
| Container style | **Implemented** | `inheritance.py` (via `extensions.style`) |
| Plugin default | **Deferred** | RFC-007 |
| Style catalog | **Implemented** | `style_catalog.py` |
| Element inline | **Implemented** | `style_copy.py` |

### 2. `STYLE_UNKNOWN_TOKEN` severity (RFC-003 §16)

RFC-003 specifies `STYLE_UNKNOWN_TOKEN` as a **warning** with optional `value` fallback.

The reference interpreter emits **error** and aborts RSM construction when a token cannot be resolved and no fallback applies. Rationale: silent fallback would violate deterministic golden IR testing (ADR-014) and the Stage 3.4 acceptance criterion “no silent repair.”

### 3. Validation codes deferred to other RFCs or build phases

| Code | Disposition | Owner |
|------|-------------|-------|
| `STYLE_INVALID_INHERITANCE` | **Deferred** | Requires `plugin_type` on RSM entries (RFC-007) |
| `STYLE_ILLEGAL_OVERRIDE` | **Deferred** | RFC-007 plugin validators |
| `STYLE_CAPABILITY_REQUIRED` | **Deferred** | RFC-008 renderer negotiation |
| `STYLE_CONFLICTING_LAYERS` | **Deferred** | Warning-only; no same-precedence conflict in current merge model |
| `STYLE_ELEMENT_MISSING` | **Equivalent** | `STYLE-RSM-005` (LLT parity) |

Catalog graph validation (`STYLE_CIRCULAR_CATALOG_REF`, `STYLE_DUPLICATE_CATALOG_ID`, `STYLE_UNKNOWN_CATALOG_REF`) runs at **build time** (Stages 3.4–3.5), not post-build RSM validation (Stage 3.6).

### 4. RSM optional fields not emitted by default

`theme_ref`, `style_catalog_resolved`, `unresolved_tokens`, and `capability_hints` on entries are **deferred** unless debug/fixture flags require them. Core contract fields (`rsm_version`, `document_id`, `entries`, `manifest`) are implemented.

---

## Consequences

- RFC-003 closure maps deferred MUSTs to this ADR or the deferred inventory in [RFC003_CLOSURE_REVIEW.md](../../../docs/development/RFC003_CLOSURE_REVIEW.md).
- Alternate compilers MAY implement full §12 layer stack; they MUST NOT assume the reference interpreter emits engine/theme/page/plugin layers.
- Changing `STYLE_UNKNOWN_TOKEN` to warning requires ADR supersession and golden IR update.

---

## Related

- [RFC-003 §12–§16](../../rfcs/RFC-003-style-model/)
- [ADR-014 Reference interpreter and golden IR tests](./ADR-014-reference-interpreter-and-golden-ir-tests.md)
- [STAGE3_4_ACCEPTANCE_REVIEW.md](../../../docs/development/STAGE3_4_ACCEPTANCE_REVIEW.md)
