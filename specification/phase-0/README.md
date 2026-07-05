# Phase 0 — Foundation Specification

> **Version:** 1.0  
> **Status:** **FROZEN** (ADR-011) — no further Phase 0 documents without v1.1 ADR  
> **Read this before anything else.**

Every AI session, RFC author, and human contributor MUST complete Phase 0 before writing code, drafting RFCs, or making architectural changes.

**Phase 0 is complete.** RFC-001 is **Accepted**. Next: [RFC-002 Layout Model](../rfcs/README.md).

---

## Required reading (in order)

| # | Document | Purpose |
|---|----------|---------|
| 0 | [Engineering Principles](./00-engineering-principles.md) | Constitution; normative language; conflict resolution |
| 1 | [Project Vision](./01-project-vision.md) | Why VDE exists; boundaries |
| 2 | [Design Philosophy](./02-design-philosophy.md) | Layer principles |
| 3 | [Glossary](./03-glossary.md) | Canonical vocabulary + **vocabulary freeze** |
| 4 | [Terminology Mapping](./04-terminology-mapping.md) | MyOPIP → VDE bridge |
| 5 | [System Architecture Overview](./05-system-architecture-overview.md) | Editor-to-renderer pipeline |
| 6 | [Repository Structure](./06-repository-structure.md) | Logical packages; monorepo OK early |
| 7 | [Contributing Guide](./07-contributing-guide.md) | Workflow; RFC/ADR; **AI guidelines** |
| 8 | [Non-Goals](./08-non-goals.md) | What VDE will not become |
| 9 | [ADR Index](./09-adr-index.md) | Reserved ADRs 001–011 |
| 10 | [Engine Invariants](./10-engine-invariants.md) | Subsystem assumptions |
| 11 | [Performance Philosophy](./11-performance-philosophy.md) | Performance mindset |
| 12 | [Compatibility Policy](./12-compatibility-policy.md) | Semver; public API contract |
| 13 | [Specification Lifecycle](./13-specification-lifecycle.md) | Draft → Frozen → Superseded |
| 14 | [Reference Implementation](./14-reference-implementation.md) | Spec vs reference vs production |
| 15 | [Error Model](./15-error-model.md) | Standard error structure |
| 16 | [Observability Philosophy](./16-observability-philosophy.md) | Traces, logs, debug overlays |

---

## Templates & indexes

| Resource | Location |
|----------|----------|
| RFC template | [`../rfcs/RFC-TEMPLATE.md`](../rfcs/RFC-TEMPLATE.md) |
| RFC index (reserved 001–015) | [`../rfcs/README.md`](../rfcs/README.md) |
| ADR template | [ADR-TEMPLATE.md](./ADR-TEMPLATE.md) |

---

## Implementation gates (ADR-011)

| Gate | Rule |
|------|------|
| RFC-001 Document Schema | **Accepted** ✓ |
| RFC-002 Layout Model | **Next** — not started |
| Production core code | RFC-001 through RFC-006 **Accepted** |
| ReportLab production renderer | RFC-006 Verified + RFC-008 Accepted |
| MyOPIP adapter cutover | Phase 7 |

---

## Amending Phase 0 after v1.0

1. ADR describing why Phase 0 must change  
2. PR updating affected documents  
3. Version bump (1.0 → 1.1)  
4. Update dependent RFC references  

**Do not expand Phase 0 further without this process.**

---

## Related

| Document | Location |
|----------|----------|
| Implementation roadmap | [`(../../docs/IMPLEMENTATION_ROADMAP.md)`](../../docs/IMPLEMENTATION_ROADMAP.md) |
| MyOPIP visual builder (legacy) | [`../../visual-builder-theme/`](../../visual-builder-theme/) |
