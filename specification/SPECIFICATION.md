# VDE Specification v1.0

> **Status:** ✅ **COMPLETE** (2026-07-05)  
> **Authority:** [ADR-016](./phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md)  
> **Distinction:** Specification version ≠ software version.

The Visual Document Engine (VDE) specification is **complete enough to build**. Implementation phase has begun. Further semantic changes require ADR → v1.1.

---

## What v1.0 contains

| Component | Status | Path |
|-----------|--------|------|
| Phase 0 Foundation | **Frozen** | [phase-0/](./phase-0/README.md) |
| RFC-001 – RFC-005 | **Frozen** | [rfcs/](./rfcs/README.md) |
| RFC-006 Render Model | **Accepted** | [rfcs/RFC-006-render-model/](./rfcs/RFC-006-render-model/) |
| Architecture Validation | **Complete** | [architecture-validation/](./architecture-validation/README.md) |
| Pipeline Specification | **Frozen** | [PIPELINE_SPECIFICATION.md](./PIPELINE_SPECIFICATION.md) |
| Conformance model | **Defined** | [CONFORMANCE.md](./CONFORMANCE.md) |
| Implementation standards | **Defined** | [IMPLEMENTATION_STANDARDS.md](./IMPLEMENTATION_STANDARDS.md) |
| ADRs 001–016 | **Accepted** | [phase-0/09-adr-index.md](./phase-0/09-adr-index.md) |

---

## Implementation phase (not part of spec v1.0)

| Project | Status | Path |
|---------|--------|------|
| **implementations/spec-validator** | **Next** | [../implementations/spec-validator/](../implementations/spec-validator/) |
| implementations/reference-interpreter | Planned | [../implementations/reference-interpreter/](../implementations/reference-interpreter/) |
| conformance | Planned | [../conformance/](../conformance/) |
| Renderers | Planned | After golden IR CI passes |

**Compiler engineer guide:** [COMPILER_ENGINEER.md](../docs/COMPILER_ENGINEER.md)

---

## Compiler pipeline (normative)

```
Source Document → LLT → RSM → RSMo → RCM → RGM → Render Model → Backend Renderer → Output
                  IR-1   IR-2  IR-3   IR-4   IR-5  IR-6
```

---

## Amendment policy

| Change | Mechanism |
|--------|-----------|
| Frozen RFC semantics | **ADR** → Specification v1.1 |
| Golden test cases | PR to [conformance](../conformance/) |
| Implementation bugs | Fix code; spec unchanged |

---

## Conformance

[CONFORMANCE.md](./CONFORMANCE.md) — Compiler Level 3 = identical IR-1…IR-6 vs reference interpreter.

Golden IR tests are the **primary CI gate**. PDF tests are secondary.

---

## Related

- [IMPLEMENTATION_ROADMAP.md](../docs/IMPLEMENTATION_ROADMAP.md)
- [COMPILER_ENGINEER.md](../docs/COMPILER_ENGINEER.md)
