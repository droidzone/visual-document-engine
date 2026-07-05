# RFC-NNN: [Title]

| Field | Value |
|-------|-------|
| **Status** | Draft \| Accepted \| Implemented \| Superseded |
| **Author(s)** | |
| **Created** | YYYY-MM-DD |
| **Updated** | YYYY-MM-DD |
| **Supersedes** | |
| **Superseded by** | |
| **Phase 0 version** | 1.0 |

> Copy this template to `specification/rfcs/RFC-NNN-short-title/README.md`  
> Use [normative language](../phase-0/00-engineering-principles.md#normative-language). Do not redefine [Glossary](../phase-0/03-glossary.md) terms.

---

## Abstract

One paragraph summary of the RFC.

---

## Motivation

What problem does this RFC solve? Why now?

---

## Goals

- Goal 1
- Goal 2

---

## Non-goals

What this RFC explicitly does **not** cover (link to [Phase 0 Non-Goals](../phase-0/08-non-goals.md) where applicable).

---

## Background

Context, prior art, MyOPIP legacy behaviour (link [Terminology Mapping](../phase-0/04-terminology-mapping.md) if relevant).

---

## Terminology

List Phase 0 glossary terms used in this RFC. **Do not redefine them.** Add sub-terms only if absolutely necessary and propose glossary updates via ADR.

---

## Requirements

### Functional requirements

| ID | Requirement |
|----|-------------|
| FR-1 | The system MUST … |

### Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | Layout MUST be O(n) in element count … |

---

## Architecture

How this RFC fits in the pipeline ([System Architecture Overview](../phase-0/05-system-architecture-overview.md)).

Diagrams encouraged.

---

## Data model

Schemas, JSON examples, type definitions. Version fields mandatory.

---

## APIs

Public interfaces (Python, JavaScript). Signatures, inputs, outputs, errors.

---

## Algorithms

Step-by-step or pseudocode for non-obvious logic. State complexity class.

---

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| | |

---

## Security

Threat model, input limits, sandboxing. Required for bindings, plugins, assets, adapters.

Link RFC-014 where applicable.

---

## Performance

Expected complexity, caching, memory. Link [Performance Philosophy](../phase-0/11-performance-philosophy.md).

---

## Testing

| Test type | Description |
|-----------|-------------|
| Unit | |
| Golden | |
| Invariant | Maps to [Engine Invariants](../phase-0/10-engine-invariants.md) |

---

## Migration

From previous schema/API versions. Deterministic migration rules. MyOPIP `visual_layout` mapping if applicable.

---

## Future work

Deferred items that this RFC enables but does not implement.

---

## Open questions

- [ ] Question 1 — **must be resolved before Accepted**

---

## References

- [RFC-XXX](./RFC-XXX-…/)
- [ADR-XXX](../phase-0/adr/ADR-XXX-….md)
- [Glossary: Term](../phase-0/03-glossary.md#term)
