# Contributing Guide

> **Version:** Phase 0 v1.0  
> How to contribute to VDE — humans and AI agents alike.

Normative language: [Engineering Principles](./00-engineering-principles.md#normative-language).

---

## Before you start

1. Read the entire [Phase 0 Foundation Specification](./README.md) in order (documents 00–16).
2. Check [IMPLEMENTATION_ROADMAP.md](../../docs/IMPLEMENTATION_ROADMAP.md) and [RFC Index](../rfcs/README.md).
3. Follow [Specification Lifecycle](./13-specification-lifecycle.md) for document maturity.
4. Search [ADRs](./09-adr-index.md) for related decisions.
5. Use [Glossary](./03-glossary.md) terms exactly — [vocabulary is frozen](./03-glossary.md#vocabulary-freeze).

---

## Development workflow

```
Phase 0 v1.0 frozen
    → RFC drafted from RFC-TEMPLATE (Phase 1)
    → RFC reviewed and Accepted
    → Implementation on feature branch
    → Unit tests + golden tests + invariant tests
    → PR review
    → Merge
```

**Do not implement production core features without Accepted RFC-001–006** (see [RFC Index](../rfcs/README.md)). Phase 3 reference prototypes excepted.

---

## RFC process

| Stage | Meaning |
|-------|---------|
| **Draft** | Work in progress; open for discussion |
| **Accepted** | Approved for implementation; API stable enough to build |
| **Implemented** | Code merged; RFC kept as spec reference |
| **Superseded** | Replaced by newer RFC; link to successor |

### RFC template

Copy [`../rfcs/RFC-TEMPLATE.md`](../rfcs/RFC-TEMPLATE.md) to `specification/rfcs/RFC-NNN-title/README.md`.

Every Accepted RFC MUST include: Abstract, Motivation, Goals, Non-goals, Terminology (links only), Requirements, Architecture, Data model, APIs, Testing, Migration (if applicable). See template for full section list.

### RFC numbering (Phase 1)

| RFC | Topic |
|-----|-------|
| RFC-001 | Schema |
| RFC-002 | Layout Model |
| RFC-003 | Style Model |
| RFC-004 | Geometry |
| RFC-005 | Constraints |
| RFC-006 | Render Tree |
| RFC-007 | Plugin System |
| RFC-008 | Renderer API |
| RFC-009 | Bindings |
| RFC-010 | Pagination |
| RFC-011 | Assets |
| RFC-012 | Fonts |
| RFC-013 | History |
| RFC-014 | Security |
| RFC-015 | Adapters |

---

## ADR process

ADRs record **why** a decision was made. They are short (1–2 pages).

- Template: [ADR-TEMPLATE.md](./ADR-TEMPLATE.md)
- File: `specification/phase-0/adr/ADR-NNN-short-title.md`
- Index: [09-adr-index.md](./09-adr-index.md)

Create a new ADR when:

- Choosing between multiple viable architectures
- Deprecating a public API pattern
- Introducing an exception to [Engineering Principles](./00-engineering-principles.md) or [Engine Invariants](./10-engine-invariants.md)
- **Amending Phase 0 v1.0 vocabulary or invariants**

Do **not** duplicate RFC content in ADRs.

---

## Testing expectations

| Layer | Minimum requirement |
|-------|---------------------|
| Validation | Unit tests for every rule; invalid fixture → expected errors |
| Migration | Golden input vN → output vN+1 JSON |
| Normalization | Default inheritance cases |
| Binding | Expression evaluation, injection safety |
| Constraints | Cycle detection, conflict reports |
| Geometry | Bounding box fixtures, viewport insets |
| Layout | Layout graph snapshots |
| Render tree | Tree structure snapshots |
| Renderer | Golden PDF/HTML; tolerance policy documented |
| Invariants | [Engine Invariants](./10-engine-invariants.md) covered where applicable |

| Golden IR | `conformance/golden/*/` — byte match; **primary CI gate** |
| Renderer golden | PDF/HTML secondary regression only |

### Running tests (once packages exist)

```bash
python -m pytest packages/vde-core/tests/
npm test --workspace=@vde/core
python -m pytest packages/vde-core/tests/test_geometry.py -v
```

---

## Pull request requirements

- [ ] RFC reference in PR description (if implementation)
- [ ] Unit tests for new public API
- [ ] No new hardcoded element types in core
- [ ] No framework imports added to `vde-core`
- [ ] Glossary terms used in public docstrings (no new synonyms)
- [ ] CHANGELOG entry (once releasing)
- [ ] ADR added if architectural decision introduced

### Review focus

1. Layer boundaries respected ([Engine Invariants](./10-engine-invariants.md))
2. Immutability preserved
3. Determinism not broken
4. MyOPIP-specific terms not leaked into core
5. Security notes addressed for bindings/plugins
6. Normative language used correctly in spec changes

---

## Guidelines for AI contributors

AI agents (Cursor, Copilot, etc.) MUST follow this operating model:

### Phase discipline

- **Specification v1.0 is complete** ([SPECIFICATION.md](../SPECIFICATION.md), [ADR-016](./adr/ADR-016-specification-v1-complete-implementation-phase.md)). You are a **compiler engineer**, not an architect.
- **The specification is normative.** Faithfully implement it. If incomplete or contradictory, **stop and propose an ADR** — do not invent architecture. See [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md).
- **Never skip validation.** All compiler input MUST pass [implementations/spec-validator](../../../implementations/spec-validator/) before IR stages.
- **Never implement from assumptions.** If an RFC is silent, draft an ADR — do not guess in code.
- **Always reference** the relevant RFC/ADR for the stage you are implementing.

### Documentation fidelity

- If documentation conflicts, **stop and report the conflict** — do not pick one source silently. Resolution order: [Engineering Principles — conflict resolution](./00-engineering-principles.md#conflict-resolution).
- **Do not introduce new terminology.** Use [Glossary](./03-glossary.md) only; propose glossary changes via ADR.
- **Prefer extending existing abstractions** over adding special cases or type-specific branches in core.

### Pipeline integrity

- **Never bypass validation or migration layers** — even for "quick" previews or tests.
- **Never mutate documents in-place** in core pipeline code ([ADR-004](./adr/ADR-004-immutable-document-transformations.md)).
- **Never add renderer imports** to `vde-core`.

### When uncertain

- **Produce an RFC draft** (from [RFC-TEMPLATE.md](../rfcs/RFC-TEMPLATE.md)) instead of code.
- **Produce an ADR draft** (from [ADR-TEMPLATE.md](./ADR-TEMPLATE.md)) instead of informal architecture changes.
- Ask for clarification rather than inferring requirements.

### MyOPIP legacy

- Use [Terminology Mapping](./04-terminology-mapping.md) when reading or touching legacy visual builder code.
- Do not modify MyOPIP production builder behaviour unless explicitly tasked (VDE is greenfield).
- Never add `csrf_exempt` or bypass security patterns in adapters without explicit request.

### Session start checklist

1. Read [COMPILER_ENGINEER.md](../../docs/COMPILER_ENGINEER.md)
2. Confirm step in [IMPLEMENTATION_ROADMAP.md](../../docs/IMPLEMENTATION_ROADMAP.md)
3. Load RFC for assigned stage only
4. Verify task does not violate [Non-Goals](./08-non-goals.md) or [Engine Invariants](./10-engine-invariants.md)

---

## Code of conduct

Standard open-source respect applies. Phase 8 release will publish a formal CODE_OF_CONDUCT.md.

---

## Questions

| Question type | Action |
|---------------|--------|
| RFC design | Discussion in RFC Draft; resolve Open Questions before Accept |
| Ambiguous glossary term | ADR + PR to [Glossary](./03-glossary.md) |
| Phase 0 amendment | ADR required ([README](./README.md#amending-phase-0-after-v10)) |
