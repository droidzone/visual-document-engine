# Versioning Standard

> **Status:** Normative  
> **Version:** 1.0.0  
> **Extends:** [phase-0/12-compatibility-policy.md](./phase-0/12-compatibility-policy.md)

VDE maintains **five independent version lines**. Confusing them breaks reproducibility and conformance claims.

---

## 1. Version lines

| Line | Field / tag | Example | What it tracks |
|------|-------------|---------|----------------|
| **Specification** | `specification_version` | `1.0` | Normative RFC bundle |
| **Reference interpreter** | package / `reference_interpreter_version` | `0.3.1` | Implementation release milestone |
| **IR schema** | `llt_version`, `rsm_version`, … | `1.0.0` | Interchange JSON schema for each IR |
| **Stage** | `stage_version` in IR manifest | `2.0.0`, `3.6.0` | Pipeline stage behaviour within an IR schema |
| **Golden corpus** | directory name | `golden-v1`, `golden-rsm-v3` | Immutable conformance snapshot |

Machine-readable registry: [../implementation-manifest.json](../implementation-manifest.json).

---

## 2. Reference interpreter semver

Reference interpreter releases track **implemented RFC milestones**:

| Version | Milestone |
|---------|-----------|
| `0.1.x` | RFC-001 — Document |
| `0.2.x` | RFC-001–002 — Document + LLT |
| `0.3.x` | RFC-001–003 — Document + LLT + RSM |
| `0.3.1` | Implementation standards (no new IR) |
| `0.4.x` | RFC-004 — RSMo (when authorized) |

**Patch** (`0.3.1`): standards, docs, bug fixes — no IR schema change.  
**Minor** within `0.3.x`: new sub-stage behaviour, golden updates, backward-compatible IR additions.  
**Major**: new IR schema version or breaking diagnostic/IR contract.

Third-party implementations SHOULD use their own semver but MUST declare which **Conformance Level** they achieve.

---

## 3. IR schema version

| IR | Schema field | Current | Frozen |
|----|--------------|---------|:------:|
| IR-1 LLT | `llt_version` | `1.0.0` | 🔒 |
| IR-2 RSM | `rsm_version` | `1.0.0` | 🔒 |
| IR-3 RSMo | `rsmo_version` | — | — |

Rules:

- IR schema **MAJOR** bump → new golden corpus directory (`golden-rsm-v4/`)
- IR schema **MINOR** bump → additive fields only; old goldens remain valid
- `stage_version` MAY increment without IR schema bump when behaviour is golden-updated but schema unchanged

---

## 4. Stage version

`manifest.stage_version` records which micro-milestone produced the IR:

| Stage | Current | Meaning |
|-------|---------|---------|
| Document | `1.0.0` | Normalization |
| LLT | `2.0.0` | Stage 2 frozen |
| RSM | `3.6.0` | Stage 3.6 validation complete |

Stage versions are **implementation audit metadata**. Alternate implementations SHOULD emit equivalent stage identifiers when matching reference output.

---

## 5. Golden corpus version

| Corpus | Interpreter | Tag | Archive |
|--------|-------------|-----|---------|
| `golden-v1` | v0.2.x | `reference-interpreter-stage2` | `conformance/archives/v0.2/` |
| `golden-rsm-v3` | v0.3.0 | `reference-interpreter-stage3-rsm-frozen` | `conformance/archives/v0.3/` |

New corpus = new directory name. **Never overwrite** frozen corpora.

---

## 6. Specification version

`specification_version: "1.0"` in IR manifest refers to the **Phase 0 + RFC v1.0** bundle ([SPECIFICATION.md](./SPECIFICATION.md)).

Specification v1.1 requires ADR + updated conformance where semantics change.

---

## 7. Relationship diagram

```
Specification 1.0
       │
       ├── IR-1 schema 1.0.0  ←── stage_version 2.0.0
       │         └── golden-v1 (interpreter 0.2.x)
       │
       ├── IR-2 schema 1.0.0  ←── stage_version 3.6.0
       │         └── golden-rsm-v3 (interpreter 0.3.0)
       │
       └── Implementation Standards 1.0.0 (interpreter 0.3.1)
```

---

## Related

- [COMPATIBILITY_STANDARD.md](./COMPATIBILITY_STANDARD.md)
- [CONFORMANCE_STANDARD.md](./CONFORMANCE_STANDARD.md)
- [../docs/development/IR_CONTRACTS.md](../docs/development/IR_CONTRACTS.md)
