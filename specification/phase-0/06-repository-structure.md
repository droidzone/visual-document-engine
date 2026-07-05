# Repository Structure

> **Version:** Phase 0 v1.0  
> Planned organization for the VDE codebase once implementation begins.

---

## Current repository layout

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

| Path | Contents |
|------|----------|
| `docs/` | [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md), [IMPLEMENTATION_ROADMAP.md](../../docs/IMPLEMENTATION_ROADMAP.md), [AI_CONTEXT.md](../../docs/AI_CONTEXT.md) |
| `specification/` | Phase 0, RFCs, architecture validation, [SPECIFICATION.md](../SPECIFICATION.md) |
| `implementations/` | Spec validator and reference interpreter (code lands here) |
| `conformance/` | Golden IR test suite — primary CI gate |
| `tools/` | Prototypes (ascii renderer, layout debugger, visual diff) |
| `scripts/` | Repo automation |

---

## Logical boundaries vs physical layout

The package structure below represents **logical architecture**, not a commitment to immediately split into multiple repositories or publishable packages.

> During early development (Phases 3–5), all packages **MAY** exist in a **single monorepo** with import-linter enforcement of boundaries. Extraction to separate PyPI/npm packages **MAY** occur at Phase 8 open-source release.

Physical layout follows logical boundaries; logical boundaries do not mandate physical separation on day one.

---

## Package layout (target)

```
vde/
├── packages/
│   ├── vde-core/                 # Python: schema, validation, migration, normalization,
│   │                             #   binding, constraints, geometry, layout, render-tree
│   ├── vde-render-reportlab/     # ReportLab renderer (Phase 5)
│   ├── vde-render-html/          # HTML renderer (post Phase 5)
│   ├── vde-render-svg/           # SVG renderer (future)
│   ├── vde-js/                   # Shared JS: document model, validation client-side,
│   │                             #   plugin SDK, editor primitives, history
│   ├── vde-django/               # Django adapter (Phase 7)
│   ├── vde-fastapi/              # FastAPI adapter (Phase 7)
│   └── vde-cli/                  # CLI: validate, migrate, render (Phase 7)
├── plugins/                      # First-party reference plugins (text, image, table, …)
├── examples/                     # Reference documents, JSON, golden outputs (Phase 2+)
├── docs/
│   ├── vde/
│   │   ├── phase-0/              # Foundation Specification (this phase)
│   │   ├── rfcs/                 # RFC-001 … RFC-015 (Phase 1)
│   │   ├── adr/                  # Architectural Decision Records (symlink or copy)
│   │   └── IMPLEMENTATION_ROADMAP.md
│   └── visual-builder-theme/     # Legacy MyOPIP docs (reference only)
├── tests/
│   ├── unit/                     # Per-layer unit tests
│   ├── golden/                   # PDF/HTML/SVG golden files
│   └── fuzz/                     # Random document generation (later)
└── tools/
    ├── ascii-renderer/           # Phase 3 prototype
    ├── layout-debugger/          # Phase 3 prototype
    └── visual-diff/              # Future
```

Phase 0 and RFC documents live under `specification/` in this repository.

---

## Naming conventions

### Python

| Item | Convention | Example |
|------|------------|---------|
| Package name | `vde_*` snake importers, `vde-*` PyPI | `vde_core`, `vde-render-reportlab` |
| Public classes | PascalCase | `LayoutEngine`, `ValidationReport` |
| Modules | snake_case | `render_tree.py`, `constraint_solver.py` |
| Tests | `test_<module>.py` | `test_geometry.py` |
| RFC implementation modules | Match RFC domain | `schema/document_v1.py` |

### JavaScript / TypeScript

| Item | Convention | Example |
|------|------------|---------|
| Package name | `@vde/core`, `@vde/js` | scoped npm |
| Files | kebab-case or camelCase matching repo | `layout-engine.ts` |
| Plugins | `@vde/plugin-<name>` | `@vde/plugin-text` |

### Document JSON

| Item | Convention | Example |
|------|------------|---------|
| Element IDs | Stable string, UUID or prefixed | `sig_abc123`, `el_uuid` |
| Schema version | Semver string in document root | `"schema_version": "1.0.0"` |
| Property keys | snake_case in JSON | `layout`, `margin_top` |

---

## Documentation layout

| Path | Contents |
|------|----------|
| `specification/phase-0/` | Foundation Specification — **read first** |
| `specification/rfcs/` | One folder per RFC: `RFC-001-schema/README.md` |
| `specification/phase-0/adr/` | ADRs (short, decision-focused) |
| `docs/IMPLEMENTATION_ROADMAP.md` | Phase 0–8 delivery plan |
| `docs/visual-builder-theme/` | Legacy MyOPIP; see [Terminology Mapping](./04-terminology-mapping.md) |

RFC documents must link to glossary terms and must not redefine terms inline.

---

## Coding standards

### General

- **Immutability:** Prefer frozen dataclasses / immutable TS types for pipeline objects.
- **No framework imports in `vde-core`:** Enforced by lint or CI import checker.
- **Logging:** INFO for pipeline stage entry/exit with document ID and schema version; ERROR with context; avoid logging full document JSON at INFO.
- **Type hints:** Required on all Python public APIs; TypeScript strict mode for `vde-js`.

### Layer boundaries

- `vde-core` must not import from `vde-render-*` or adapters.
- Renderers depend on `vde-core` render-tree types only.
- Plugins register via entry points / manifest; core discovers at runtime.

### Tests

- Unit tests colocated: `vde_core/tests/` or `tests/unit/test_<layer>.py`
- Golden files: `tests/golden/<renderer>/<case>.pdf`
- Every public API function has at least one unit test before merge.

### Security

- Binding expression evaluator runs sandboxed (RFC-014).
- Document size limits (element count, nesting depth) enforced in validation.
- Asset URLs validated in adapters, not blindly fetched by core.

---

## Versioning

| Artifact | Version policy |
|----------|----------------|
| Document schema | Semver; migration per minor bump when breaking |
| `vde-core` public API | Semver; breaking changes only on major |
| Plugins | Independent semver; declare compatible engine range |
| RFCs | Dated status: Draft → Accepted → Superseded |

---

## Git workflow (preview)

- `main` — stable, release-ready
- `develop` — integration branch (if used)
- Feature branches: `rfc-001-schema`, `feat/reportlab-text-node`
- ADRs and RFCs merged to `main` independently of implementation when **Accepted**

Details in [Contributing Guide](./07-contributing-guide.md).
