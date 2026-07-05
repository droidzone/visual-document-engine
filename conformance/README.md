# VDE Conformance Suite

> **Status:** Planned — standalone artifact ([ADR-016](../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))  
> **Role:** Primary CI gate for **any** VDE compiler implementation (Python, Rust, Go, TypeScript, Java, C#)

**Semantic equality via golden IRs — not PDF comparison.**

---

## Structure

```
conformance/
  README.md
  fixtures/                    ← real-world corpus (promote to spec-tests)
    myopip/
    invoices/
    certificates/
    lab_reports/
  spec-tests/                  ← behavioral golden IR cases
    document/minimal/
      source.json
      manifest.json
      expected_normalized.json
      expected_llt.json
    containers/
    ordering/
    migration/
    validation/
    regression/
```

Each case includes `source.json`, `manifest.json`, and golden IR files referenced by the manifest.

### Frozen corpora

| Directory | Purpose |
|-----------|---------|
| `golden-v1/` | **Immutable** Stage 2 LLT freeze — never overwrite |
| `spec-tests/` | Living suite — add new cases here |

Future specification versions: `golden-v1.1/`, `golden-v2/`, etc.

---

## Running

From `implementations/reference-interpreter/`:

```bash
pip install -e .
pytest tests/test_stage2_llt.py   # all LLT conformance cases
pytest                            # full suite (Stage 1 + Stage 2)
```

Regenerate goldens after intentional compiler changes:

```bash
PYTHONPATH=. python tests/generate_llt_fixtures.py
```

---

## Adding cases

1. Add `source.json` under `spec-tests/NNN-name/` (valid per implementations/spec-validator)
2. Run reference interpreter to generate golden files under `golden/NNN-name/`
3. Human-review golden JSON — spec artifacts, not noise
4. PR with case README describing exercised property

Target: **dozens → hundreds** of cases.

---

## Case catalog (Stage 2.5)

| Category | Cases | Focus |
|----------|-------|-------|
| `document/` | 4 | minimal, empty, single-page, multi-page |
| `containers/` | 8 | flow, overlay, flex, grid, nesting |
| `ordering/` | 4 | flow_sequence, child order stability |
| `migration/` | 4 | MyOPIP-style patterns |
| `validation/` | 8 | LAYOUT_* and VAL-* failure cases |
| **Total** | **29** | Manifest-driven pytest discovery |

---

## Canonical JSON

Byte-for-byte comparison requires canonical JSON policy (key order, float formatting) — normative in future ADR-017.

---

## Related

- [CONFORMANCE.md](../specification/CONFORMANCE.md)
- [implementations/reference-interpreter](../implementations/reference-interpreter/)
- [COMPILER_ENGINEER.md](../docs/COMPILER_ENGINEER.md)
