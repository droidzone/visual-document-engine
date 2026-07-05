# implementations/spec-validator

> **Status:** Planned — **first implementation project** ([ADR-016](../../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))  
> **Role:** Entry point for every VDE implementation. No IRs. No rendering.

Validate and normalize documents before any compiler stage runs.

---

## Responsibility

```
Document JSON
    ↓
Schema Validation (RFC-001)
    ↓
RFC Validation (rules per RFC-001–006 document-level checks)
    ↓
Normalized JSON
    ↓
PASS / FAIL
```

**No LLT. No RSM. No geometry. No rendering.**

---

## Pipeline (internal)

```
Document
    ↓
RFC-001 validator   (schema, required fields, refs, VAL-* rules)
    ↓
RFC-002 validator   (layout structure preconditions)
    ↓
RFC-003 validator   (style structure preconditions)
    ↓
RFC-004 validator   (spatial declarations preconditions)
    ↓
RFC-005 validator   (constraint declarations preconditions)
    ↓
RFC-006 validator   (document-level RM preconditions — N/A at input)
    ↓
Normalization       (defaults, canonical ordering)
    ↓
ValidationReport + normalized document
```

RFC-002–005 validators at document input validate **authoring-time** constraints — not IR output.

---

## CLI (planned)

```bash
vde validate source.json                    # PASS / FAIL + errors
vde validate source.json --normalize -o out.json
vde validate source.json --report report.json
```

Exit code `0` = pass; non-zero = validation errors.

---

## Output

### ValidationReport

| Field | Semantics |
|-------|-----------|
| `valid` | Boolean |
| `errors[]` | `{ code, message, path, source_id? }` |
| `warnings[]` | Non-fatal issues |
| `schema_version` | Document schema version validated |

Error codes follow RFC-001 `VAL_*` and stage-specific prefixes.

### Normalized document

RFC-001 conformant JSON with defaults applied. Immutable input; writes new file.

---

## Design rules

| Rule | Requirement |
|------|-------------|
| Pure validation | No IR construction |
| Deterministic | Same input → same report + normalized output |
| No side effects | No network, no asset loading |
| Fast | O(n) in elements; suitable for editor on-save |

---

## Dependencies

- Normative: [RFC-001](../../../specification/rfcs/RFC-001-document-schema/)
- Cross-checks: RFC-002–005 document-level rules only

---

## Tests

- Unit test every `VAL_*` rule
- Golden: invalid fixtures → expected error codes
- Golden: valid fixtures → canonical normalized JSON

---

## What comes next

After validator is solid → [implementations/reference-interpreter](../implementations/reference-interpreter/) assumes validator output only.

---

## Related

- [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md)
- [IMPLEMENTATION_ROADMAP.md](../../docs/IMPLEMENTATION_ROADMAP.md)
