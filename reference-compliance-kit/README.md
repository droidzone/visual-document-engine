# Reference Compliance Kit

> **Version:** 1.0.0  
> **Status:** v0.3.1 — initial kit layout  
> **Purpose:** Enable third-party implementations to verify VDE conformance without depending on Python

The Reference Compliance Kit is the **portable verification bundle** for the VDE specification ecosystem. It turns conformance from "run pytest in the reference repo" into "run one command with your compiler."

---

## Contents (monorepo layout)

This repository ships the kit **in place** — no separate download required yet. Paths are stable for packaging:

```
reference-compliance-kit/
  README.md                 ← this file
  manifest.json             ← machine-readable index
  run-reference.sh          ← reference Python runner (informative)

conformance/                ← shared corpora (linked by manifest)
  spec-tests/               ← living golden cases + manifests
  fixtures/                 ← token catalogs, serialization vectors
  golden-v1/                ← frozen IR-1 corpus
  golden-rsm-v3/            ← frozen IR-2 corpus
  archives/                 ← release snapshots

specification/              ← RFCs + Implementation Standards
  IMPLEMENTATION_STANDARDS.md
  IR_SERIALIZATION.md
  DIAGNOSTIC_STANDARD.md
  CONFORMANCE_STANDARD.md
  VERSIONING_STANDARD.md
  COMPATIBILITY_STANDARD.md
```

Future: tarball `vde-reference-compliance-kit-1.0.0.tar.gz` bundling the above paths.

---

## Quick start (reference interpreter)

From repository root:

```bash
cd implementations/reference-interpreter
pip install -e ".[dev]"
./../../reference-compliance-kit/run-reference.sh
```

Expected output ends with conformance level and pass counts.

---

## Alternate implementation workflow

1. **Read** [CONFORMANCE_STANDARD.md](../specification/CONFORMANCE_STANDARD.md) — determine target level.
2. **Implement** [IR_SERIALIZATION.md](../specification/IR_SERIALIZATION.md) — byte-identical JSON.
3. **Implement** [DIAGNOSTIC_STANDARD.md](../specification/DIAGNOSTIC_STANDARD.md) — comparable errors.
4. **Load** each `conformance/spec-tests/**/manifest.json` case.
5. **Compile** `source.json` to target IR.
6. **Compare** `canonical_bytes(output)` to expected golden (or verify `expected_errors` on failure).
7. **Run** contract invariants from `manifest.json` `contract_tests` section (see kit manifest).

---

## Conformance levels (current)

| Level | RFCs | Required corpus |
|-------|------|-----------------|
| 0 | RFC-001 | `document/`, validation VAL-* |
| 1 | + RFC-002 | + `containers/`, `ordering/`, `migration/` |
| 2 | + RFC-003 | + `rsm/` |
| 3 | + RFC-004 | + `rsmo/` (future) |

Reference interpreter v0.3.x: **Level 2**.

---

## Reporting

Implementations SHOULD emit:

```
RFC-001  PASS
RFC-002  PASS
RFC-003  PASS
Overall  VDE Conformance Level 2
```

See [CONFORMANCE_STANDARD.md](../specification/CONFORMANCE_STANDARD.md) §6.

---

## Related

- [manifest.json](./manifest.json)
- [../implementation-manifest.json](../implementation-manifest.json)
- [../docs/development/IR_CONTRACTS.md](../docs/development/IR_CONTRACTS.md)
