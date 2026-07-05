# 001-minimal

> **Exercises:** Smallest valid RFC-001 document through all IR stages.

## Golden files

| File | Status |
|------|--------|
| `golden/llt.json` | Pending reference interpreter |
| `golden/rsm.json` | Pending |
| `golden/rsmo.json` | Pending |
| `golden/rcm.json` | Pending |
| `golden/rgm.json` | Pending |
| `golden/rm.json` | Pending |

## Source

From [RFC-001 minimal-document.json](../../docs/vde/rfcs/RFC-001-document-schema/examples/minimal-document.json).

Generate golden files after vde-reference-interpreter lands:

```bash
vde compile source.json --emit-golden golden/
```
