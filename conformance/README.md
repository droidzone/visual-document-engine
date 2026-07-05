# VDE Conformance Suite

> **Status:** Planned — standalone artifact ([ADR-016](../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))  
> **Role:** Primary CI gate for **any** VDE compiler implementation (Python, Rust, Go, TypeScript, Java, C#)

**Semantic equality via golden IRs — not PDF comparison.**

---

## Structure

```
conformance/
  README.md
  spec-tests/
    001-minimal/
      source.json              ← RFC-001 document input
    002-flow/
    003-overlay/
    ...
  golden/
    001-minimal/
      llt.json                 ← expected IR-1 (pending)
      rsm.json                 ← expected IR-2
      rsmo.json                ← expected IR-3
      rcm.json                 ← expected IR-4
      rgm.json                 ← expected IR-5
      rm.json                  ← expected IR-6 Render Model
```

---

## CI gate

```
conformance/spec-tests/<case>/source.json
    ↓  implementations/reference-interpreter (or any conforming compiler)
    ↓  compare each stage to conformance/golden/<case>/*.json
    PASS / FAIL
```

**Renderer tests run only after IR gate passes.**

---

## Running (planned)

```bash
conformance run                    # all cases
conformance run 001-minimal        # single case
conformance run --stage rm         # one IR stage across cases
```

---

## Adding cases

1. Add `source.json` under `spec-tests/NNN-name/` (valid per implementations/spec-validator)
2. Run reference interpreter to generate golden files under `golden/NNN-name/`
3. Human-review golden JSON — spec artifacts, not noise
4. PR with case README describing exercised property

Target: **dozens → hundreds** of cases.

---

## Case catalog (planned)

| Case | Focus |
|------|-------|
| 001-minimal | Smallest valid document |
| 002-flow | Vertical flow sequence |
| 003-overlay | Overlay + repeat |
| 004-groups | Selection groups (non-render) |
| 005-prescription | MyOPIP migration prescription |
| 006-image | Image fit/crop |
| 007-multi-page | Multiple pages |

---

## Canonical JSON

Byte-for-byte comparison requires canonical JSON policy (key order, float formatting) — normative in future ADR-017.

---

## Related

- [CONFORMANCE.md](../specification/CONFORMANCE.md)
- [implementations/reference-interpreter](../implementations/reference-interpreter/)
- [COMPILER_ENGINEER.md](../docs/COMPILER_ENGINEER.md)
