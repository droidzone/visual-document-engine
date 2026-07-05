# 001-minimal

> **Status:** Scaffold — golden files pending Reference Interpreter  
> **Exercises:** Smallest valid RFC-001 document through IR-1–4

## Purpose

Verify the pipeline handles a minimal document:

- One page
- One root container
- One element
- Empty theme/style defaults

## Files

| File | Status |
|------|--------|
| `source.json` | ✅ From RFC-001 example |
| `expected_llt.json` | Pending Reference Interpreter |
| `expected_rsm.json` | Pending Reference Interpreter |
| `expected_rsmo.json` | Pending Reference Interpreter |
| `expected_rcm.json` | Pending Reference Interpreter |
| `expected_rgm.json` | Pending RFC-006 / RGM spec |
| `expected_render_model.json` | Pending Reference Interpreter |

## Source

Copied from [RFC-001 minimal-document.json](../../rfcs/RFC-001-document-schema/examples/minimal-document.json).

When Reference Interpreter lands, run:

```bash
vde-compile source.json --emit-all expected_
```

Review outputs, commit as golden files.
