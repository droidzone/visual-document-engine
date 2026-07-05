# RFC Index — Reserved Numbers

> **Numbers are fixed.** Do not renumber. New topics use RFC-016+.

Lifecycle: [Specification Lifecycle](../phase-0/13-specification-lifecycle.md)  
Template: [RFC-TEMPLATE.md](./RFC-TEMPLATE.md)

---

## Architecture freeze (ADR-012, ADR-013, ADR-015)

**RFC-001 through RFC-005 are Accepted and frozen.** Semantic changes REQUIRE ADR.

**RFC-006** is **Render Model (IR-6)** — not backend render tree ([ADR-015](../phase-0/adr/ADR-015-render-model-vs-backend-render-tree.md)).

---

## Reserved RFCs (Phase 1)

| RFC | Title | Status | Directory |
|-----|-------|--------|-----------|
| **RFC-001** | Document Schema | **Accepted** | [RFC-001-document-schema/](./RFC-001-document-schema/) |
| **RFC-002** | Layout Model | **Accepted** | [RFC-002-layout-model/](./RFC-002-layout-model/) |
| **RFC-003** | Style Model | **Accepted** | [RFC-003-style-model/](./RFC-003-style-model/) |
| **RFC-004** | Spatial Model | **Accepted** | [RFC-004-spatial-model/](./RFC-004-spatial-model/) |
| **RFC-005** | Constraint Model | **Accepted** | [RFC-005-constraint-model/](./RFC-005-constraint-model/) |
| **RFC-006** | **Render Model (RM)** | **Accepted** | [RFC-006-render-model/](./RFC-006-render-model/) |
| **RFC-007** | Plugin System | *Reserved* | `RFC-007-plugin-system/` |
| **RFC-008** | Renderer API | *Reserved* | `RFC-008-renderer-api/` |
| **RFC-009** | Data Binding | *Reserved* | `RFC-009-data-binding/` |
| **RFC-010** | Pagination | *Reserved* | `RFC-010-pagination/` |
| **RFC-011** | Asset System | *Reserved* | `RFC-011-asset-system/` |
| **RFC-012** | Font System | *Reserved* | `RFC-012-font-system/` |
| **RFC-013** | History | *Reserved* | `RFC-013-history/` |
| **RFC-014** | Security | *Reserved* | `RFC-014-security/` |
| **RFC-015** | Adapters | *Reserved* | `RFC-015-adapters/` |

---

## Implementation gate

**Compiler conformance:** RFC-001–006 Accepted + [Conformance Level 3](../CONFORMANCE.md).

---

## Intermediate Representations (IRs)

| IR | Artifact | RFC / ADR |
|----|----------|-----------|
| IR-1 | LLT | RFC-002 |
| IR-2 | RSM | RFC-003 |
| IR-3 | RSMo | RFC-004 |
| IR-4 | RCM | RFC-005 |
| IR-5 | RGM | ADR-012, ADR-013 |
| IR-6 | **Render Model (RM)** | RFC-006 |

**Not an IR:** Backend Render Tree (renderer-internal per ADR-015)

---

## Architecture Validation (complete)

[Architecture Validation Report](../architecture-validation/ARCHITECTURE_VALIDATION_REPORT.md) · [Pipeline Specification](../PIPELINE_SPECIFICATION.md)

**VDE Specification v1.0:** [Frozen](../SPECIFICATION.md)

## Next steps

1. **Reference Interpreter** — [implementations/reference-interpreter/](../implementations/reference-interpreter/README.md)
2. **Golden IR Tests** — [spec-tests/](../spec-tests/README.md)
3. **Renderers** — RM → backend render tree → output ([CONFORMANCE.md](../CONFORMANCE.md))

**RFC-006 Accepted.** Stop writing RFCs until executable specification is proven.

---

## Related

- [IMPLEMENTATION_ROADMAP.md](../docs/IMPLEMENTATION_ROADMAP.md)
- [CONFORMANCE.md](../CONFORMANCE.md)
- [Phase 0 Foundation](../phase-0/README.md)
