# Visual Document Engine (VDE)

> **VDE Specification v1.0 — COMPLETE** · **Implementation phase** ([COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md))

A **document compiler**. The spec is normative; implementations prove it.

---

## Start here (implementation)

### [→ Compiler Engineer Guide](./COMPILER_ENGINEER.md) ← **read first**

### [→ VDE Specification v1.0 (complete)](./SPECIFICATION.md)

### [→ Implementation Roadmap](./IMPLEMENTATION_ROADMAP.md)

---

## Implementation projects

| Project | Step | Path |
|---------|------|------|
| **vde-spec-validator** | 1 — **NOW** | [../vde-spec-validator/](../vde-spec-validator/) |
| vde-reference-interpreter | 2 | [../vde-reference-interpreter/](../vde-reference-interpreter/) |
| vde-conformance | 5 | [../vde-conformance/](../vde-conformance/) |

---

## Compiler pipeline (normative spec)

```
Document → LLT → RSM → RSMo → RCM → RGM → Render Model → Renderer → Output
         IR-1  IR-2  IR-3  IR-4  IR-5  IR-6
```

RFC-001–006: **Accepted**. Architecture: **frozen** (ADR only).

---

## Specification docs

| Index | Path |
|-------|------|
| RFCs | [rfcs/README.md](./rfcs/README.md) |
| ADRs | [phase-0/09-adr-index.md](./phase-0/09-adr-index.md) |
| Conformance | [CONFORMANCE.md](./CONFORMANCE.md) |
| Pipeline | [PIPELINE_SPECIFICATION.md](./PIPELINE_SPECIFICATION.md) |
