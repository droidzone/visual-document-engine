# Diagnostic Standard

> **Status:** Normative  
> **Version:** 1.0.0  
> **Extends:** [phase-0/15-error-model.md](./phase-0/15-error-model.md)

All VDE compiler implementations MUST emit diagnostics in this interchange format. Adapters MAY localize `message` but MUST preserve `code`, `category`, and `severity`.

---

## 1. Diagnostic object

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `category` | string | MUST | Subsystem (see §2) |
| `code` | string | MUST | Stable machine-readable identifier — **frozen** once published |
| `severity` | enum | MUST | `error` \| `warning` \| `info` |
| `message` | string | MUST | Human-readable description (MAY be localized) |
| `location` | object | SHOULD | Source anchor (see §3) |
| `suggested_fix` | string | MAY | Actionable remediation |
| `details` | object | MAY | Structured context — no secrets |
| `related` | array | MAY | Related node/property references (see §4) |
| `hints` | array of string | MAY | Short suggestions for tooling |

### Severity semantics

| Severity | Pipeline behaviour |
|----------|------------------|
| `error` | Stage MUST fail; no downstream IR for failed path |
| `warning` | MAY proceed; MUST appear in report |
| `info` | MAY proceed; diagnostic only |

---

## 2. Categories (frozen set for v1.0)

| Category | Stage / RFC | Status |
|----------|-------------|:------:|
| `validation` | RFC-001 document | 🔒 |
| `layout` | RFC-002 LLT | 🔒 |
| `style` | RFC-003 RSM | 🔒 |
| `geometry` | RFC-004 | Reserved |
| `constraint` | RFC-005 | Reserved |
| `render_tree` | RFC-006 | Reserved |
| `render` | Renderer | Reserved |
| `plugin` | RFC-007 | Reserved |
| `asset` | RFC-011 | Reserved |
| `adapter` | Host | Reserved |
| `migration` | Migration | Reserved |

New categories require ADR + minor standard revision.

---

## 3. Location object

| Field | Type | When present |
|-------|------|--------------|
| `document_id` | string (UUID) | Document-scoped errors |
| `schema_version` | string | Document validation |
| `page_id` | string | Page-scoped |
| `element_id` | string | Element-scoped |
| `source_id` | string | IR pipeline (LLT/RSM node id) |
| `path` | string | JSON Pointer or JSONPath-style path to property |
| `pipeline_stage` | string | `document` \| `llt` \| `rsm` \| … |
| `validation_category` | string | `structural` \| `semantic` (style validation) |
| `property` | string | Leaf property name within style (optional shorthand) |

Not all fields apply to every diagnostic. `pipeline_stage` MUST be set for pipeline-stage diagnostics.

---

## 4. Related nodes and hints

```json
{
  "related": [
    { "source_id": "container_body", "role": "parent" }
  ],
  "hints": [
    "Add element to a container's child_element_ids"
  ]
}
```

`related` is MAY today; implementations SHOULD populate when the error involves multiple nodes.

---

## 5. Stage report

Each pipeline stage emits a **stage diagnostics** block:

```json
{
  "stage": "llt",
  "ok": true,
  "errors": [],
  "warnings": [],
  "info": [],
  "timing_ms": 1.234,
  "input_hash": "<sha256>",
  "output_hash": "<sha256>",
  "stats": {}
}
```

Full compile report:

```json
{
  "valid": false,
  "stages": [ /* stage blocks in pipeline order */ ]
}
```

---

## 6. Deterministic ordering

When multiple diagnostics are emitted, implementations MUST sort before output:

1. `location.element_id` or `location.source_id` (empty last)
2. `location.path`
3. `code`
4. `message`

Reference: `validators/style/ordering.py` in reference interpreter.

---

## 7. Frozen diagnostic codes (Reference Interpreter v0.3.x)

Once a code appears in a **frozen release** or **conformance expect_failure** manifest, its meaning MUST NOT change without ADR + compatibility note + semver bump per [COMPATIBILITY_STANDARD.md](./COMPATIBILITY_STANDARD.md).

### Document (`validation`)

| Code | Severity | Frozen |
|------|----------|:------:|
| `VAL-001` … `VAL-015` | error | 🔒 |
| `VALID_NOT_OBJECT` | error | 🔒 |
| `VALID_UNKNOWN_PLUGIN` | error | 🔒 |
| `VALIDATION_PASSED` | info | 🔒 |

### Layout (`layout`)

| Code | Severity | Frozen |
|------|----------|:------:|
| `LLT-003` … `LLT-008` | error | 🔒 |
| `LAYOUT_*` | error | 🔒 |
| `LLT_BUILT` | info | 🔒 |

### Style (`style`)

| Code | Severity | Frozen |
|------|----------|:------:|
| `STYLE-RSM-001` … `006` | error | 🔒 |
| `STYLE_UNKNOWN_PROPERTY` | error | 🔒 |
| `STYLE_INVALID_VALUE` | error | 🔒 |
| `STYLE_UNRESOLVED_TOKEN` | error | 🔒 |
| `STYLE_UNKNOWN_TOKEN` | error | 🔒 (ADR-018: stricter than RFC-003 warning) |
| `STYLE_DUPLICATE_TOKEN` | error | 🔒 |
| `STYLE_TOKEN_CYCLE` | error | 🔒 |
| `STYLE_*` catalog codes | error | 🔒 |
| `RSM_BUILD_FAILED` | error | 🔒 |
| `RSM_BUILT` | info | 🔒 |

### Pipeline

| Code | Severity | Frozen |
|------|----------|:------:|
| `STAGE_NOT_IMPLEMENTED` | error | 🔒 |

**Code freeze policy:** Same as IR schema freeze — ADR, golden migration if behaviour changes, [COMPATIBILITY_NOTES.md](../docs/development/COMPATIBILITY_NOTES.md) entry.

---

## 8. Conformance diagnostics tests

Failure cases in `conformance/spec-tests/` declare `expected_errors` in `manifest.json`. Implementations MUST emit at least one listed code (set intersection) on failure paths.

---

## Related

- [IR_SERIALIZATION.md](./IR_SERIALIZATION.md)
- [CONFORMANCE_STANDARD.md](./CONFORMANCE_STANDARD.md)
- [phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md](./phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md)
