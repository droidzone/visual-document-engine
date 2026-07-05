# IR Serialization Standard

> **Status:** Normative  
> **Version:** 1.0.0  
> **Applies to:** All interchange JSON (documents, IR-1 … IR-6, diagnostics reports, conformance goldens)

Golden IR tests compare **canonical UTF-8 bytes**. Two conforming implementations MUST produce identical bytes for the same normalized input and token catalog, excluding release metadata defined below.

This standard normatively defines canonical JSON for VDE. It extends [RFC-001 §12](./rfcs/RFC-001-document-schema/README.md) document canonicalization to all pipeline IRs.

---

## 1. Encoding

| Rule | Requirement |
|------|-------------|
| Character encoding | **UTF-8** only |
| BOM | MUST NOT emit byte-order mark |
| Line endings | **LF** (`\n`) at end of written golden files; IR byte comparison uses UTF-8 content without requiring trailing newline in in-memory `canonical_bytes()` |
| Invalid UTF-8 in input | MUST reject at parse time |

---

## 2. String normalization

| Rule | Requirement |
|------|-------------|
| Unicode form | All string values MUST be normalized to **NFC** before serialization and after parse |
| Escape sequences | Use JSON string escaping per RFC 8259; non-ASCII MAY appear as literal UTF-8 in output (`ensure_ascii=false` equivalent) |
| Comparison | Implementations MUST NFC-normalize before hashing or golden comparison |

---

## 3. Object key ordering

| Rule | Requirement |
|------|-------------|
| Key sort order | Object keys MUST be serialized in **Unicode code point ascending order** (equivalent to sorted UTF-8 byte order for ASCII keys) |
| Deep sort | `canonicalize()` MUST recursively sort all nested objects |
| Duplicate keys | MUST NOT appear in interchange JSON (parse as error or reject) |

---

## 4. Whitespace and formatting

| Rule | Requirement |
|------|-------------|
| Insignificant whitespace | MUST NOT appear between tokens |
| Indentation | MUST NOT use pretty-print for golden or checksum output |
| Compact form | `{"a":1,"b":2}` not `{ "a": 1, "b": 2 }` |

---

## 5. Numbers

| Type | Serialization rule |
|------|-------------------|
| Integer | Decimal digits only, no leading zeros except `0` itself |
| Float with integer value | MUST serialize as integer when `value == trunc(value)` and `\|value\| < 1e15` |
| Other floats | Use language `repr` that preserves value; strip trailing `.0` from integer-like repr |
| `-0` | MUST NOT appear; normalize to `0` |
| NaN, Infinity | MUST NOT appear in interchange JSON |
| Number in document schema | Prefer strings for logical quantities (e.g. `"12pt"`) where RFC defines string form |

Reference implementation: `_format_number()` in `implementations/reference-interpreter/src/vde/io/json_io.py`.

---

## 6. Null, boolean, array

| Type | Rule |
|------|------|
| `null` | Literal `null` |
| Boolean | `true` / `false` lowercase |
| Array | Preserve **semantic order** defined by IR schema; arrays are NOT sorted unless schema requires |
| Empty array | `[]` |
| Empty object | `{}` |

**Array ordering:** LLT child order, RSM `entries` sort by `source_id`, diagnostic lists sorted per [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md).

---

## 7. IR manifest (all IR types)

Every IR SHOULD include a `manifest` object:

```json
{
  "ir_type": "LLT",
  "ir_version": "1.0.0",
  "stage_version": "2.0.0",
  "generated_by": "reference-interpreter",
  "source_schema": "1.0.0",
  "compiler_version": "0.3.1",
  "specification_version": "1.0",
  "checksum": "<sha256 of canonical normalized document>",
  "generated_at": null
}
```

| Field | Golden comparison |
|-------|-------------------|
| `compiler_version` | **Excluded** when comparing against frozen corpora from earlier interpreter releases |
| `generated_at` | MUST be `null` for deterministic goldens |
| All other manifest fields | **Included** in byte comparison |

Reference: `GOLDEN_COMPARE_EXCLUDE_MANIFEST_KEYS` in reference interpreter.

---

## 8. Checksums and hashes

| Rule | Requirement |
|------|-------------|
| Algorithm | SHA-256 |
| Input | `canonical_bytes()` of the object being checksummed (typically normalized document) |
| Encoding | Lowercase hex string, 64 characters |

---

## 9. Reference algorithm (informative)

Independent implementations MUST match the **output bytes** of this algorithm, not necessarily the code structure:

```
function canonicalize(value):
    if value is object:
        return { sort_keys(k): canonicalize(value[k]) for k in keys(value) }
    if value is array:
        return [ canonicalize(item) for item in value ]
    if value is string:
        return nfc_normalize(value)
    return value

function canonical_bytes(value):
    return utf8_encode(compact_json(canonicalize(value)))
```

Provide a **language-neutral test vector file** at `conformance/fixtures/serialization/canonical-vectors.json` (reference interpreter validates against it).

---

## 10. Frozen IR schemas

| IR | Schema field | Frozen version |
|----|--------------|----------------|
| IR-1 LLT | `llt_version` | `1.0.0` |
| IR-2 RSM | `rsm_version` | `1.0.0` |

Schema field changes require [COMPATIBILITY_STANDARD.md](./COMPATIBILITY_STANDARD.md) major bump + new golden corpus directory.

---

## Related

- [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md)
- [CONFORMANCE_STANDARD.md](./CONFORMANCE_STANDARD.md)
- [../docs/development/IR_CONTRACTS.md](../docs/development/IR_CONTRACTS.md)
