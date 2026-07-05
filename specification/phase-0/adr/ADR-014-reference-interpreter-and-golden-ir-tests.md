# ADR-014: Reference Interpreter and Golden IR Conformance Tests

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-05 |
| **Depends on** | ADR-013 |

## Context

VDE Specification v1.0 freezes semantics (ADR-013). Specifications that cannot be executed drift. Browser engines debug DOM → CSSOM → layout → paint trees, not pixels. LLVM has `opt` and lit tests. VDE needs the same: **IR golden tests**, not PDF golden tests as the primary conformance mechanism.

The Reference Interpreter is not a production engine. It is the **canonical executable specification** — the golden implementation every other implementation must match.

## Decision

### 1. Reference Interpreter

Create `implementations/reference-interpreter/` at the repository root (or under `vde/` per [Repository Structure](../06-repository-structure.md) amendment).

**Purpose only:**

```
Read Document (JSON)
    → Generate llt.json      (IR-1)
    → Generate rsm.json      (IR-2)
    → Generate rsmo.json     (IR-3)
    → Generate rcm.json      (IR-4)
    → Generate rgm.json      (IR-5)      [after RGM spec]
    → Generate render_model.json (IR-6)  [after RFC-006]
```

**Explicit non-goals:**

- No UI
- No Django, Vue, or web framework
- No ReportLab, PDF, HTML, or SVG output
- No renderer of any kind

Every stage outputs **JSON**. JSON in, JSON out.

### 2. Golden IR Conformance Suite

Create `spec-tests/` — the **conformance suite**, not unit tests for one language.

Structure per case:

```
spec-tests/
  001-minimal/
    source.json
    expected_llt.json
    expected_rsm.json
    expected_rsmo.json
    expected_rcm.json
    expected_rgm.json          # when IR-5 defined
    expected_render_model.json   # when RFC-006 Accepted
  002-overlay/
  003-grid/
  004-flow/
  ...
```

Each implementation (Reference Interpreter, Python, Rust, Go, TypeScript, Java, C#) MUST produce **byte-identical or canonically-equivalent JSON** (canonical JSON policy TBD in Reference Interpreter README) for every case.

### 3. RFC-006 scope boundary

RFC-006 defines **Render Model (IR-6) only** — the `render_model.json` schema and composition rules:

```
Render Model = compose(LLT, RSM, RSMo, RCM, RGM, bound_content)
```

RFC-006 MUST NOT specify PDF, HTML, SVG, Canvas API, or backend render trees.

### 4. Renderer placement

Renderers are **adapters**:

```
render_model.json → Backend Render Tree → PDF   (ReportLab)
render_model.json → Backend Render Tree → HTML
render_model.json → Backend Render Tree → SVG
```

First renderer (ReportLab) begins **only after** Golden IR tests pass for the Reference Interpreter.

PDF golden tests MAY exist as secondary regression tests for a specific renderer; they are NOT the primary conformance criterion (ADR-007 amended in spirit — IR equality first).

### 5. Debugging protocol

When output is wrong:

1. Identify failing pipeline stage via golden IR diff
2. Inspect intermediate JSON at that stage
3. Only then inspect renderer output if IR-6 matches golden

**"Show me the Render Model"** — not "show me the PDF."

### 6. Roadmap order (binding)

```
RFC-006 Render Model
    ↓
Reference Interpreter
    ↓
Golden IR Conformance Suite (spec-tests/)
    ↓
ReportLab Renderer
    ↓
HTML Renderer
    ↓
SVG Renderer
```

Production core code gate (ADR-011) is amended: **Reference Interpreter + initial golden IR suite MUST exist before first renderer merges.**

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| PDF as first executable | Hides IR bugs; renderer-coupled debugging |
| Implementation before RFC-006 | Render Tree schema undefined |
| Single-language tests only | No cross-language conformance |
| Skip reference interpreter; tests only | No golden reference for dispute resolution |

## Consequences

**Positive:** Every RFC becomes testable; renderers interchangeable; VDE differentiated from PDF libraries.

**Negative:** Delay before first PDF; Reference Interpreter maintenance burden.

**Neutral:** `implementations/reference-interpreter/` and `spec-tests/` start as scaffolding; grow with RFC-006.

## References

- [SPECIFICATION.md](../../SPECIFICATION.md)
- [implementations/reference-interpreter/README.md](../../../implementations/reference-interpreter/README.md)
- [conformance/README.md](../../../conformance/README.md)
- ADR-001 Render Tree IR
- ADR-007 Deterministic Rendering
- ADR-013 Specification v1.0 Freeze
