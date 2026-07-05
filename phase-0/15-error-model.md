# Error Model

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — full code registry in RFC-001 / RFC-014  
> **Phase 0 defines structure; RFCs define exhaustive codes.**

All VDE subsystems MUST emit errors following this structure. Adapters MAY localize `message` but MUST preserve `code` and `category`.

Normative language: [00-engineering-principles.md](./00-engineering-principles.md#normative-language).

---

## Error structure

Every error object MUST contain:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | MUST | Subsystem (see below) |
| `code` | string | MUST | Stable machine-readable identifier |
| `severity` | enum | MUST | `error` \| `warning` \| `info` |
| `location` | object | SHOULD | Where in document/pipeline |
| `message` | string | MUST | Human-readable description |
| `suggested_fix` | string | MAY | Actionable remediation |
| `details` | object | MAY | Structured context (no secrets) |

### Location object

```json
{
  "document_id": "uuid",
  "schema_version": "1.0.0",
  "page_id": "page_1",
  "element_id": "el_abc",
  "path": "elements[3].layout.width",
  "pipeline_stage": "validation"
}
```

Not all fields apply to every error. `pipeline_stage` MUST be set for pipeline errors.

---

## Categories

| Category | Source layer | Example codes (illustrative) |
|----------|--------------|------------------------------|
| `validation` | Validation | `VALID_DUPLICATE_ID`, `VALID_UNKNOWN_PLUGIN` |
| `migration` | Migration | `MIGR_UNSUPPORTED_VERSION`, `MIGR_FAILED` |
| `binding` | Data binding | `BIND_UNRESOLVED`, `BIND_EXPRESSION_SYNTAX` |
| `constraint` | Constraint solver | `CONSTR_CYCLE`, `CONSTR_IMPOSSIBLE` |
| `geometry` | Geometry engine | `GEOM_INVALID_BOX`, `GEOM_ZERO_VIEWPORT` |
| `layout` | Layout engine | `LAYOUT_OVERFLOW`, `LAYOUT_PAGINATION_FAILED` |
| `render_tree` | Render tree generator | `RTREE_INVALID_NODE` |
| `render` | Renderer | `RENDER_UNSUPPORTED_NODE`, `RENDER_FONT_MISSING` |
| `plugin` | Plugin loader | `PLUGIN_INCOMPATIBLE_ENGINE`, `PLUGIN_LOAD_FAILED` |
| `asset` | Asset resolution | `ASSET_NOT_FOUND`, `ASSET_TOO_LARGE` |
| `adapter` | Host adapters | `ADAPTER_AUTH`, `ADAPTER_CONFIG` |

RFC-014 Security MUST extend categories for injection and sandbox violations.

---

## Severity rules

| Severity | Meaning | Pipeline behaviour |
|----------|---------|-------------------|
| `error` | Cannot proceed | MUST abort stage; no partial render tree to renderer |
| `warning` | Degraded but valid | MAY proceed; MUST appear in validation report |
| `info` | Informational | MAY proceed; logged only |

Renderers MUST NOT receive render trees when any `error`-severity issue exists in upstream stages ([ADR-010](./adr/ADR-010-validation-before-rendering.md)).

---

## Aggregation

Validation and layout stages MAY return **multiple errors** in one report:

```json
{
  "ok": false,
  "errors": [ /* error objects */ ],
  "warnings": [ /* error objects with severity warning */ ]
}
```

Reports MUST NOT mutate the input document.

---

## Adapter mapping

HTTP adapters SHOULD map:

- `error` → 4xx (client) or 422 (validation)
- `adapter` auth errors → 401/403
- Include full error array in JSON body for AI and tooling consumption

---

## AI and diagnostics

Stable `code` values enable:

- AI agents to apply `suggested_fix` without guessing
- CI to assert expected validation failures
- Layout debugger to jump to `location.path`

New codes require RFC or patch to this document's registry appendix (Phase 1).

---

## Related

- [Observability Philosophy](./16-observability-philosophy.md)
- RFC-014 Security
- [Engine Invariants](./10-engine-invariants.md)
