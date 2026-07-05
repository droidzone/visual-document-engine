# Compatibility Policy

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

This document is the **compatibility contract** for anyone building on VDE: host applications, plugin authors, renderer implementers, and adapter maintainers.

Normative language: [00-engineering-principles.md](./00-engineering-principles.md#normative-language).

---

## Semantic versioning

All versioned artifacts MUST use [Semantic Versioning 2.0.0](https://semver.org/) (`MAJOR.MINOR.PATCH`):

| Artifact | Version field | Example |
|----------|---------------|---------|
| Document schema | `schema_version` in document JSON | `1.0.0` |
| `vde-core` public API | package version | `0.1.0` |
| Plugins | plugin manifest `version` + `engine_compat` | `2.1.0`, `^1.0.0` |
| Renderers | package version + render-tree schema compat | `1.0.0` |
| RFCs | status + optional `spec_version` in header | Accepted, v1.0 |

---

## Breaking vs non-breaking changes

### Document schema

| Change type | Semver | Migration required |
|-------------|--------|-------------------|
| Add optional field with default | MINOR | No (normalization supplies default) |
| Add required field | MAJOR | Yes |
| Remove field | MAJOR | Yes |
| Change field semantics | MAJOR | Yes |
| Rename field | MAJOR | Yes (migration maps old → new) |

### Public API (`vde-core`, `vde-js`)

| Change type | Semver |
|-------------|--------|
| Add new public function/class | MINOR |
| Deprecate (keep working) | MINOR + deprecation notice |
| Remove or change signature | MAJOR |
| Change error codes (see [Error Model](./15-error-model.md)) | MAJOR |

### Plugins

| Change type | Plugin semver |
|-------------|---------------|
| Add optional property | MINOR |
| Remove/rename property | MAJOR |
| Change layout behaviour | MAJOR (may change output) |

---

## Public vs internal APIs

### Public (stable contract)

Documented in Accepted RFCs. Semver and deprecation policy apply:

- `Document`, `LayoutEngine`, `ValidationEngine`, `Renderer` interfaces (Python)
- `Editor`, `Canvas`, `Plugin`, `History` interfaces (JavaScript)
- Plugin registration API
- Render tree node schema (RFC-006)
- Standard error types ([Error Model](./15-error-model.md))

### Internal (unstable)

MAY change without semver bump:

- Module-private functions
- Test utilities
- Prototype tools (Phase 3 ASCII renderer, layout debugger)
- Adapter internals not documented in RFC-015

Host applications MUST NOT import internal modules. CI SHOULD enforce via `vde-core` package exports.

---

## Plugin compatibility guarantees

1. A plugin MUST declare `engine_compat`: semver range of `vde-core` it supports (e.g. `"^1.0.0"`).
2. Core MUST reject plugins outside compatible range at load time with a clear error ([Error Model](./15-error-model.md)).
3. Core MUST NOT break plugin API within a MAJOR engine version without a deprecation period of at least one MINOR release (documented in CHANGELOG).
4. Plugins MUST NOT depend on other plugins unless explicitly declared as optional `peer_plugins`.

---

## Renderer compatibility guarantees

1. Renderers MUST declare compatible **render tree schema version** (RFC-006).
2. A renderer that does not support a render-tree node type MUST emit `RENDER_UNSUPPORTED_NODE` (not silent skip) unless RFC-008 defines optional capability flags.
3. Visual parity across renderers is tested via shared render-tree fixtures (Phase 5+); exact pixel match is not guaranteed across backends.

---

## Schema compatibility rules

1. Every **document** MUST include `schema_version` ([Engine Invariants](./10-engine-invariants.md)).
2. Core MUST support loading all schema versions within the current MAJOR via migration chain.
3. Migration MUST be deterministic and idempotent: migrating v1→v2 twice yields same result as once.
4. Saving always writes the **latest** schema version supported by the installed engine (unless adapter pins version).

---

## Deprecation policy

| Stage | Duration | Requirement |
|-------|----------|-------------|
| **Announced** | Release N | `DeprecationWarning` in logs; docs marked deprecated |
| **Supported** | ≥ 1 MINOR release | Old API still works |
| **Removed** | MAJOR release N+1 | Removal noted in CHANGELOG and migration guide |

Deprecated document fields MUST remain readable via migration until next MAJOR schema version.

---

## Related

- [Specification Lifecycle](./13-specification-lifecycle.md)
- [ADR-009: Versioned schema](./adr/ADR-009-versioned-schema.md)
- RFC-001 Document Schema (Phase 1)
