# Visual Document Engine (VDE) — Implementation Roadmap

> **VDE Specification v1.0: COMPLETE** · **Phase: Implementation** ([ADR-016](../specification/phase-0/adr/ADR-016-specification-v1-complete-implementation-phase.md))

Stop designing architecture. Prove the architecture through implementation.

**Every AI/human session:** Read [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md) first.

---

## ✅ Phase 1 — Specification (COMPLETE)

| Deliverable | Status |
|-------------|--------|
| Phase 0 Foundation | Frozen |
| RFC-001 – RFC-006 | Accepted |
| Architecture Validation | Complete |
| [SPECIFICATION.md](../specification/SPECIFICATION.md) | **v1.0 Complete** |

No new semantic RFCs until implementation proves a gap (ADR required).

---

## 🔨 Phase 2 — Implementation (NOW)

Execute in this order:

| Step | Project | Purpose |
|------|---------|---------|
| **1** | [**implementations/spec-validator**](../implementations/spec-validator/) | Document → validate → normalize. **No IRs.** Entry point for everything. |
| **2** | [**implementations/reference-interpreter**](../implementations/reference-interpreter/) | Pure stage functions: Document → LLT → … → RM |
| **3** | **IR Inspector** | `vde inspect doc.json` — DevTools for every stage |
| **4** | **IR Diff** | `vde diff old.rm.json new.rm.json` |
| **5** | [**conformance**](../conformance/) | Golden IR suite — **primary CI gate** |
| **6** | ReportLab renderer | Dumb RM consumer: `for node in rm: draw(node)` |
| **7** | HTML renderer | Same RM input |
| **8** | SVG renderer | Same RM input |
| **9** | Vue editor + adapters | Mutate Document only; IRs always derived |

---

## Step 1 detail: implementations/spec-validator

```
Document JSON → RFC-001…005 validation → Normalized JSON → PASS/FAIL
```

No LLT. No RSM. No geometry. No rendering.

Every later stage assumes validator output.

---

## Step 2 detail: Reference interpreter

Each stage = pure function, independently executable:

```bash
vde build-llt | vde build-rsm | vde build-rsmo | vde build-rcm | vde build-rgm | vde build-rm
vde compile doc.json -o render_model.json
```

---

## Step 5 detail: Golden IR CI

```
source.json → compiler → compare to conformance/golden/*/*.json
```

Byte-for-byte match required (canonical JSON). Renderer tests **only after** IR gate passes.

---

## Phase 3 — Production & ecosystem

Multi-language compilers · Editor · Server adapters · Open source release

---

## Dependency flow

```
Specification v1.0          ✅ COMPLETE
    ↓
implementations/spec-validator          ← NOW
    ↓
implementations/reference-interpreter
    ↓
IR Inspector + IR Diff
    ↓
conformance (golden CI)
    ↓
Renderers (ReportLab → HTML → SVG)
    ↓
Editor + adapters
```

---

## Related

- [COMPILER_ENGINEER.md](./COMPILER_ENGINEER.md)
- [CONFORMANCE.md](../specification/CONFORMANCE.md)
- [PIPELINE_SPECIFICATION.md](../specification/PIPELINE_SPECIFICATION.md)
