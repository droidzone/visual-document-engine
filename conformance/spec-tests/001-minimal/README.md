# 001-minimal

> **Exercises:** Smallest valid RFC-001 document through all IR stages.

## Golden files

Expected outputs live in [`../../golden/001-minimal/`](../../golden/001-minimal/).

| File | Status |
|------|--------|
| `llt.json` | Pending reference interpreter |
| `rsm.json` | Pending |
| `rsmo.json` | Pending |
| `rcm.json` | Pending |
| `rgm.json` | Pending |
| `rm.json` | Pending |

## Source

From [RFC-001 minimal-document.json](../../../specification/rfcs/RFC-001-document-schema/examples/minimal-document.json).

Generate golden files after implementations/reference-interpreter lands:

```bash
vde compile source.json --emit-golden ../../golden/001-minimal/
```
