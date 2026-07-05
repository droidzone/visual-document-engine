# Design Philosophy

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

These principles are **mandatory**. Every RFC, layer, plugin, and adapter must comply. When implementation conflicts with a principle, the implementation is wrong unless an ADR explicitly documents an exception.

For immutable rules and conflict resolution order, see [Engineering Principles](./00-engineering-principles.md) (read that document first).

---

## 1. Deterministic

The same document JSON, theme, binding data, and renderer configuration must always produce **identical output** regardless of:

- Operating system
- Python or Node runtime version (within supported ranges)
- Execution environment (local, CI, server)
- Order of parallel operations (layout must not depend on non-deterministic iteration)

Non-determinism is permitted only in explicitly documented places (e.g. timestamp bindings resolved at render time), and those values must be injectable for golden tests.

---

## 2. Framework independent (core)

The **core engine** must not depend on:

- Django, Flask, FastAPI
- Vue, React, Svelte
- ReportLab, WeasyPrint, or any specific renderer

Adapters may depend on frameworks. The core must not.

---

## 3. Renderer independent (layout)

The layout engine must never know whether output is PDF, HTML, SVG, Canvas, PNG, or React PDF.

Layout produces a **Layout Graph** and **Render Tree**. Renderers consume the render tree only. Renderers never read raw document JSON.

---

## 4. Plugin driven

The engine must not contain hardcoded element implementations.

Everything — element types, property editors, validators, default sizes, layout rules, renderer hooks, migrations — is provided through a **plugin registry**.

No switch statements on element type in core code.

---

## 5. Versioned and backward compatible

Every document declares a **schema version**.

Schema changes require **migrations**. Migrations are deterministic: same input version always yields same output version.

Public APIs remain backward compatible within major versions.

---

## 6. Immutable transformations

Input documents are **never mutated** during processing.

Every layer (validation, migration, normalization, binding, layout, render-tree generation) produces a **new immutable object**.

---

## 7. Single responsibility per layer

Each architectural layer has exactly one job. No layer performs work belonging to another.

See [System Architecture Overview](./05-system-architecture-overview.md) for the layer list and boundaries.

Violations to avoid:

- Renderers computing layout
- Validators modifying documents
- Binding engine drawing content
- Geometry engine importing ReportLab

---

## 8. No duplicated truth

Information lives in **one canonical place** in the document model:

| Concern | Canonical section |
|---------|-------------------|
| Position and size | `layout` |
| Visual appearance | `style` (or inherited theme) |
| Runtime behaviour | `behavior` |
| Data expressions | `binding` |
| Element identity and type | element root + plugin |

Do not store the same semantic in both `x_pt` and a constraint object without migration/normalization rules.

---

## 9. Testable in isolation

Every layer must be independently testable without running upstream or downstream layers (via fixtures and interfaces).

Integration tests exist, but unit tests per subsystem are required before merge.

---

## 10. Security by design for extensibility

Externally extensible subsystems (bindings, plugins, user-supplied expressions) must be evaluated for:

- Template injection
- Untrusted plugin behaviour
- Malicious document payloads (deep nesting, cycle bombs, oversized assets)

See RFC-014 (Security) and [ADR-005](./adr/ADR-005-framework-independence.md).

---

## 11. Theme separated from layout

**Layout** determines geometry and structure.

**Theme** determines fonts, colours, borders, spacing tokens, icons.

**Content** comes from bindings and host data.

Themes contain no positions. Layout contains no colour/font literals except overrides.

---

## 12. Documented decisions

Significant architectural choices require an **ADR** (see [ADR Index](./09-adr-index.md)). RFCs describe *what* to build; ADRs record *why*.

---

## Engineering rules (summary)

1. Never place business logic inside renderers.
2. Never duplicate information across model sections.
3. Never mutate input documents during processing.
4. Every transformation produces a new immutable object.
5. Every layer has one responsibility.
6. Every public API must remain backward compatible within its major version.
7. Every document must declare its schema version.
8. Every schema change requires a migration.
9. Every plugin must be independently installable.
10. Every subsystem must be unit tested before integration.
11. The engine must not depend on MyOPIP-specific concepts, naming, or workflows.
12. Architectural decisions should be documented through ADRs before or alongside implementation.
13. Performance targets should be defined and measured as the project matures.
14. Public extension points must have stable interfaces and clear versioning policies.
15. Security must be evaluated for every externally extensible subsystem.
