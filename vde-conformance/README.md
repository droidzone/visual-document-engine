# VDE Conformance Suite

> **Status:** Planned — standalone artifact ([ADR-016](../docs/vde/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))  
> **Role:** Primary CI gate for **any** VDE compiler implementation (Python, Rust, Go, TypeScript, Java, C#)

**Semantic equality via golden IRs — not PDF comparison.**

---

## Structure

```
vde-conformance/
  README.md
  spec-tests/
    001-minimal/
      source.json              ← RFC-001 document input
      golden/
        llt.json               ← expected IR-1 (pending)
        rsm.json               ← expected IR-2
        rsmo.json              ← expected IR-3
        rcm.json               ← expected IR-4
        rgm.json               ← expected IR-5
        rm.json                ← expected IR-6 Render Model
    002-flow/
    003-overlay/
    004-groups/
    005-prescription/
    ...
```

---

## CI gate

```
source.json
    ↓  vde-reference-interpreter (or any conforming compiler)
    ↓  compare each stage to golden/*.json
    PASS / FAIL
```

**Renderer tests run only after IR gate passes.**

---

## Running (planned)

```bash
vde-conformance run                    # all cases
vde-conformance run 001-minimal        # single case
vde-conformance run --stage rm         # one IR stage across cases
```

---

## Adding cases

1. Add `source.json` (valid per vde-spec-validator)
2. Run reference interpreter to generate golden files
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

## Migration from docs/vde/spec-tests/

Legacy path [docs/vde/spec-tests/](../docs/vde/spec-tests/) redirects here. New cases go in this repository root project.

---

## Related

- [CONFORMANCE.md](../docs/vde/CONFORMANCE.md)
- [vde-reference-interpreter](../vde-reference-interpreter/)
- [COMPILER_ENGINEER.md](../docs/vde/COMPILER_ENGINEER.md)
