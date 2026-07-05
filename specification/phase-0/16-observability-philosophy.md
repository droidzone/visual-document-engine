# Observability Philosophy

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — instrumentation details in RFCs and Phase 4+ implementation  
> **Philosophy now; benchmarks and tooling later.**

VDE targets **deterministic debugging**: given the same inputs, diagnostics MUST explain *what* happened, *where*, and *why* — without guessing.

Correctness before observability overhead ([Performance Philosophy](./11-performance-philosophy.md)).

---

## Principles

1. **Structured over printf** — Logs MUST be machine-parseable (JSON lines or equivalent).
2. **Correlate by document** — Every log line SHOULD include `document_id`, `schema_version`, `pipeline_stage`.
3. **Traces are optional artifacts** — Pipeline MAY emit trace files when debug flag set; MUST NOT affect output.
4. **No secrets in logs** — Binding data, auth tokens, PII MUST be redacted by adapters.
5. **Observability MUST NOT mutate pipeline** — Tracing is read-only side channel.

---

## Log levels

| Level | Use |
|-------|-----|
| ERROR | Pipeline abort; [Error Model](./15-error-model.md) `error` severity |
| WARN | Degraded path; validation warnings |
| INFO | Stage entry/exit; page count; render duration |
| DEBUG | Per-element layout decisions (off in production default) |

---

## Trace types

| Trace | Stage | Contents |
|-------|-------|----------|
| **Validation trace** | Validation | Rules fired, error/warning list |
| **Migration trace** | Migration | Version path, transforms applied |
| **Binding trace** | Data binding | Expression → resolved value (redacted) |
| **Constraint trace** | Constraint solver | Graph, resolution order, conflicts |
| **Layout trace** | Layout | Layout graph snapshot or diff |
| **Render trace** | Render tree + renderer | Node visit order, timings |

Phase 3 **layout debugger** consumes layout and render traces.

---

## Pipeline snapshots

When `VDE_DEBUG=1` or adapter debug mode:

- MAY write immutable snapshots after each stage (`document_v1.json`, `layout_graph.json`, `render_tree.json`)
- Snapshots MUST match [Reference Implementation](./14-reference-implementation.md) fixtures for regression

Snapshots enable AI agents and humans to diff failing runs without re-running full host app.

---

## Timing metrics

| Metric | Stage | Note |
|--------|-------|------|
| `vde.validation.ms` | Validation | Per document |
| `vde.layout.ms` | Layout | Per document |
| `vde.render.ms` | Renderer | Per page optional |
| `vde.pipeline.ms` | End-to-end | Adapter responsibility |

Numeric SLO targets belong in RFCs after Phase 5 baselines exist — not in Phase 0.

---

## Debug overlays

Editor and HTML viewer (Phase 3/6) MAY render:

- Bounding boxes
- Viewport regions
- Constraint edges
- Flow direction
- Sticky/overlay bands

Overlays read from layout graph; MUST NOT recompute layout in editor.

---

## Cross-renderer comparison

Visual diff tooling (future) SHOULD compare:

1. Render tree hash (strict)
2. Golden PDF/HTML (tolerance policy per ADR)

Observability MUST support explaining tree hash mismatches.

---

## Related

- [Error Model](./15-error-model.md)
- [Contributing Guide — AI session checklist](./07-contributing-guide.md#guidelines-for-ai-contributors)
- Phase 3 Layout Debugger ([IMPLEMENTATION_ROADMAP](../../docs/IMPLEMENTATION_ROADMAP.md))
