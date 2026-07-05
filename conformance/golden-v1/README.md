# golden-v1 — Frozen LLT corpus

> **Immutable.** Do not modify files in this directory.

This is the Stage 2 frozen conformance snapshot (2026-07-05, tag `reference-interpreter-stage2`).

Future specification versions get new directories:

- `golden-v1.1/`
- `golden-v2/`

**Never overwrite old goldens.**

Living conformance cases continue under `../spec-tests/`. New cases are added there first; promote to a new golden directory only at explicit freeze milestones.

## Verify

```bash
cd implementations/reference-interpreter
pytest tests/test_golden_v1.py
```


Cases frozen: **20**
