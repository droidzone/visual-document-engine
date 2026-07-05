# VDE Compiler Engineer Guide

> **Effective:** 2026-07-05 ([ADR-016](../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))  
> **Audience:** Every human and AI session working on VDE **implementation**

---

## The rule

> **The specification is normative. Your task is to faithfully implement it. If the specification appears incomplete or contradictory, stop and propose an ADR. Do not invent architecture.**

This single rule prevents months of rework.

---

## Role change

| Before (architecture phase) | Now (implementation phase) |
|----------------------------|----------------------------|
| Design RFCs | Implement RFCs |
| Explore pipeline alternatives | Pure functions: Input → Output |
| Architecture validation docs | Golden IR tests |
| "What should the model be?" | "Does output match golden JSON?" |

You are a **compiler engineer**, not an architect.

---

## Normative sources (read order)

1. [SPECIFICATION.md](../specification/SPECIFICATION.md) — v1.0 complete manifest
2. Relevant RFC for your stage (RFC-001–006)
3. [PIPELINE_SPECIFICATION.md](../specification/PIPELINE_SPECIFICATION.md)
4. [CONFORMANCE.md](../specification/CONFORMANCE.md)
5. Applicable ADRs

Do **not** redefine glossary terms. Do **not** skip validation.

---

## When to stop and propose an ADR

Stop implementation and draft ADR-017+ when:

- Specification is **silent** on required behavior
- Two RFC sections **contradict** each other
- Implementation requires a **new architectural concept**
- You want to change **frozen** RFC-001–005 semantics

Do **not** silently patch around gaps in code.

---

## Implementation projects (execution order)

| # | Project | Your job |
|---|---------|----------|
| 1 | [implementations/spec-validator](../implementations/spec-validator/) | Validate + normalize documents only |
| 2 | [implementations/reference-interpreter](../implementations/reference-interpreter/) | Pure IR stage functions |
| 3 | IR Inspector | `vde inspect doc.json` — print every stage |
| 4 | IR Diff | `vde diff old.rm.json new.rm.json` |
| 5 | [conformance](../conformance/) | Golden IR files; CI gate |
| 6 | Renderers | Consume `render_model.json` only — dumb `draw(node)` loop |

---

## Stage discipline

Each compiler stage:

```
Input IR (or Document)
    ↓
Pure function — no global state, no side effects
    ↓
Output IR
```

Independently runnable:

```bash
vde build-llt  source.json -o llt.json
vde build-rsm  source.json -o rsm.json
vde build-rsmo llt.json rsm.json -o rsmo.json
vde build-rcm  … -o rcm.json
vde build-rgm  … -o rgm.json
vde build-rm   … -o render_model.json
```

---

## Debugging protocol

1. Run **validator** — fix document errors first
2. Run **inspect** — find failing stage
3. Run **diff** — compare against golden IR
4. **"Show me the Render Model"** — not the PDF
5. Only then inspect renderer output

---

## Forbidden without ADR

- New IR stages or renamed IRs
- Backend commands in Render Model
- Layout algorithms in renderer
- Mutating input documents or prior IRs
- Bypassing validator
- PDF golden tests as primary CI gate
- Framework imports in core compiler packages

---

## Session start checklist

1. Confirm phase in [IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md)
2. Read [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md) (this file)
3. Load RFC for assigned stage only
4. Check [conformance](../conformance/) for golden fixtures
5. Implement; match golden output; open ADR if blocked

---

## Related

- [Contributing Guide — AI contributors](../specification/phase-0/07-contributing-guide.md#guidelines-for-ai-contributors)
- [ADR-016 Implementation Phase](../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md)
