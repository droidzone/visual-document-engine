# golden-rsm-v3 — Frozen RSM corpus

> **Immutable.** Do not modify files in this directory.

Stage 3 frozen conformance snapshot (2026-07-05, tag `reference-interpreter-stage3-rsm-frozen`).

| Property | Value |
|----------|-------|
| **Stage version** | `3.6.0` |
| **Active cases** | 45 |
| **Source** | `conformance/spec-tests/rsm/` at freeze |
| **Deferred (excluded)** | `inherit-keyword` |

Future specification versions get new directories (`golden-rsm-v3.1/`, `golden-rsm-v4/`). **Never overwrite old goldens.**

Living conformance cases continue under `../spec-tests/rsm/`.

## Verify

```bash
cd implementations/reference-interpreter
pytest tests/test_golden_rsm_v3.py
```

## Related

- [RFC003_CLOSURE_REVIEW.md](../../docs/development/RFC003_CLOSURE_REVIEW.md)
- [golden-v1](../golden-v1/)
- [implementation-manifest.json](../../implementation-manifest.json)
