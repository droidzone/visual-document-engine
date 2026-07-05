# Visual Document Engine (VDE)

> **VDE Specification v1.0 — COMPLETE** · **Implementation phase** ([docs/COMPILER_ENGINEER.md](./docs/COMPILER_ENGINEER.md))

A **document compiler**. The spec is normative; implementations prove it.

---

## Repository layout

```
visual-document-engine/
├── docs/                          # Contributor guides, roadmap, AI context
├── specification/                 # Normative spec (Phase 0, RFCs, validation)
├── implementations/
│   ├── reference-interpreter/
│   └── spec-validator/
├── conformance/
│   ├── spec-tests/
│   └── golden/
├── tools/
└── scripts/
```

---

## Start here (implementation)

### [→ Compiler Engineer Guide](./docs/COMPILER_ENGINEER.md) ← **read first**

### [→ VDE Specification v1.0 (complete)](./specification/SPECIFICATION.md)

### [→ Implementation Roadmap](./docs/IMPLEMENTATION_ROADMAP.md)

---

## Implementation projects

| Project | Step | Path |
|---------|------|------|
| **spec-validator** | 1 — **NOW** | [implementations/spec-validator/](./implementations/spec-validator/) |
| reference-interpreter | 2 | [implementations/reference-interpreter/](./implementations/reference-interpreter/) |
| conformance | 5 | [conformance/](./conformance/) |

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
| RFCs | [specification/rfcs/README.md](./specification/rfcs/README.md) |
| ADRs | [specification/phase-0/09-adr-index.md](./specification/phase-0/09-adr-index.md) |
| Conformance | [specification/CONFORMANCE.md](./specification/CONFORMANCE.md) |
| Pipeline | [specification/PIPELINE_SPECIFICATION.md](./specification/PIPELINE_SPECIFICATION.md) |
| AI context | [docs/AI_CONTEXT.md](./docs/AI_CONTEXT.md) |
