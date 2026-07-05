# Conformance Archives

> **Immutable release snapshots** — never modify files after creation.

Each reference interpreter release that freezes an IR corpus copies the golden directory here for historical reproduction.

| Release | Interpreter | Tag | Archive |
|---------|-------------|-----|---------|
| v0.2 | RFC-001–002 | `reference-interpreter-stage2` | [v0.2/golden-v1/](v0.2/golden-v1/) |
| v0.3 | RFC-001–003 | `reference-interpreter-stage3-rsm-frozen` | [v0.3/golden-rsm-v3/](v0.3/golden-rsm-v3/) |

Living conformance cases remain in `../spec-tests/`. Promote to a new golden directory + archive entry only at explicit freeze milestones.

## Verify archived corpora

```bash
cd implementations/reference-interpreter
pytest tests/test_golden_v1.py tests/test_golden_rsm_v3.py
```

## Related

- [golden-v1](../golden-v1/) — active IR-1 frozen corpus
- [golden-rsm-v3](../golden-rsm-v3/) — active IR-2 frozen corpus
- [implementation-manifest.json](../../implementation-manifest.json)
