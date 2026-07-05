# implementations/reference-interpreter

> **Status:** Planned — **second implementation project** (after [implementations/spec-validator](../implementations/spec-validator/))  
> **Role:** Canonical executable specification — golden IR author

Pure functions: normalized document → IR-1 … IR-6.

---

## Prerequisites

Input MUST pass [implementations/spec-validator](../implementations/spec-validator/). Never compile raw unvalidated documents.

---

## Stage functions

Each stage is a **pure function** with no global state:

| Stage | Input | Output | RFC |
|-------|-------|--------|-----|
| `build_llt` | Normalized document | `llt.json` | RFC-002 |
| `build_rsm` | Normalized document + theme | `rsm.json` | RFC-003 |
| `build_rsmo` | LLT + RSM | `rsmo.json` | RFC-004 |
| `build_rcm` | LLT + RSM + RSMo + doc | `rcm.json` | RFC-005 |
| `build_rgm` | IR-1–4 + solver | `rgm.json` | ADR-012/013 |
| `build_rm` | IR-1–5 + bound content | `render_model.json` | RFC-006 |

---

## CLI — independent stages

```bash
vde build-llt  doc.json -o llt.json
vde build-rsm  doc.json -o rsm.json
vde build-rsmo llt.json rsm.json -o rsmo.json
vde build-rcm  llt.json rsm.json rsmo.json doc.json -o rcm.json
vde build-rgm  … -o rgm.json
vde build-rm   … -o render_model.json

vde compile doc.json -o render_model.json    # full pipeline
```

---

## IR Inspector

DevTools equivalent:

```bash
vde inspect prescription.json
# prints summary of each stage (or writes to --out-dir)
```

```bash
vde inspect prescription.json --stage rsm --out rsm.json
```

---

## IR Diff

```bash
vde diff old/render_model.json new/render_model.json
```

Reports:

- Added / removed nodes
- Changed geometry
- Changed style refs
- Changed paint order
- Changed content

---

## Non-goals

- No PDF, HTML, SVG
- No UI
- No Django / Vue

---

## Conformance

Must match [conformance](../conformance/) golden IRs byte-for-byte (canonical JSON).

---

## Related

- [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md)
- [conformance](../conformance/)
