# VDE Conformance

> **Status:** v1.0 (2026-07-05)  
> **Authority:** [ADR-015](./phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)

VDE separates **compiler conformance** (identical IRs) from **renderer conformance** (correct output from Render Model).

Specification version ([SPECIFICATION.md](./SPECIFICATION.md)) and conformance level are distinct from implementation software version.

---

## Compiler Conformance

An implementation that compiles documents to intermediate representations.

### Level 1 — Document through IR-4

Produces identical outputs for all [spec-tests](./spec-tests/) cases through:

| Stage | Golden file |
|-------|-------------|
| IR-1 LLT | `expected_llt.json` |
| IR-2 RSM | `expected_rsm.json` |
| IR-3 RSMo | `expected_rsmo.json` |
| IR-4 RCM | `expected_rcm.json` |

**Requires:** RFC-001, RFC-002, RFC-003, RFC-004, RFC-005

### Level 2 — Through IR-5 (RGM)

Level 1 plus:

| Stage | Golden file |
|-------|-------------|
| IR-5 RGM | `expected_rgm.json` |

**Requires:** Level 1 + RGM schema (RFC-006 or ADR normative)

### Level 3 — Full compiler (IR-6)

Level 2 plus:

| Stage | Golden file |
|-------|-------------|
| IR-6 Render Model | `expected_render_model.json` |

**Requires:** Level 2 + [RFC-006 Render Model](./rfcs/README.md)

```
VDE Compiler Conformance Level 3
  ✓ RFC-001 Document Schema
  ✓ RFC-002 Layout Model (LLT)
  ✓ RFC-003 Style Model (RSM)
  ✓ RFC-004 Spatial Model (RSMo)
  ✓ RFC-005 Constraint Model (RCM)
  ✓ RFC-006 Render Model (RM)
  → Produces identical IR-1 … IR-6 vs Reference Interpreter
```

Third parties MAY implement **compiler only** (Level 3) with no renderer.

---

## Renderer Conformance

An implementation that consumes **Render Model (IR-6)** and produces device output.

Renderers do **NOT** participate in IR golden tests. They declare:

| Declaration | Purpose |
|-------------|---------|
| **Render Capabilities** | Which RM features are supported (ADR-015) |
| **Backend** | ReportLab, HTML, SVG, Canvas, Skia, … |
| **Conformance tier** | Visual/regression test suite passed |

```
Renderer Conformance (example)
  Input:  render_model.json (from golden spec-tests)
  Output: PDF / HTML / SVG / …
  Claims: Render Capabilities { opacity: required, blend_mode: optional, … }
  Tests:  renderer-specific regression suite (secondary to IR golden tests)
```

| Renderer | Status |
|----------|--------|
| ReportLab → PDF | Planned (first) |
| HTML | Planned |
| SVG | Planned |
| Canvas | Planned |

Third parties MAY implement **renderer only** against published RM schema and golden `render_model.json` fixtures.

---

## Reference Interpreter

The [Reference Interpreter](../../vde-reference-interpreter/) is the **authoritative compiler** for golden IR files. Other implementations claim Level 3 conformance by matching its output.

Golden files live in [vde-conformance](../../vde-conformance/spec-tests/).

---

## What is NOT conformance

| Not primary conformance | Role |
|-------------------------|------|
| PDF byte equality | Secondary renderer regression |
| HTML DOM string match | Secondary renderer regression |
| Editor UI behavior | Out of compiler scope |
| Backend render tree structure | Implementation-private |

---

## Related

- [spec-tests/README.md](./spec-tests/README.md)
- [ADR-014 Reference Interpreter](./phase-0/adr/ADR-014-reference-interpreter-and-golden-ir-tests.md)
- [ADR-015 Render Model](./phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)
