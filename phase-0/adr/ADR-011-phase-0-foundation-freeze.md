# ADR-011: Phase 0 v1.0 Foundation Freeze

## Status

Accepted

## Context

Phase 0 grew into professional architecture documentation (documents 00–16, templates, reserved RFC/ADR numbers). Continuing to expand Phase 0 informally while drafting RFCs risks never reaching executable specifications.

Architecture review (final): **stop enhancing Phase 0**; begin RFC-001.

## Decision

1. Phase 0 is declared **v1.0** and **frozen** upon completion of documents **00–16** and templates.
2. Phase 0 vocabulary is **canonical**; RFCs MUST NOT redefine glossary terms ([Vocabulary Freeze](../03-glossary.md#vocabulary-freeze)).
3. Amendments to Phase 0 after v1.0 REQUIRE an ADR and version bump (1.0 → 1.1).
4. Phase 1 (RFC development) begins with **RFC-001 Document Schema**.
5. **Production core code MUST NOT merge** until RFC-001 through RFC-006 are **Accepted** ([RFC Index](../../rfcs/README.md)).

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Perpetual Phase 0 polish | Delays architecture execution |
| Freeze at 11 documents only | Missing compatibility, lifecycle, error model |
| Code alongside RFC-001 Draft | Violates specification-first principle |

## Consequences

**Positive:** RFC-001+ reference stable Phase 0 v1.0; clear stop line for foundation work.

**Negative:** Glossary gaps require ADR overhead (intentional).

**Neutral:** Archives tagged `phase-0-v1.0`.

## References

- [phase-0/README.md](../README.md)
- [Specification Lifecycle](../13-specification-lifecycle.md)
- [RFC Index](../../rfcs/README.md)
- [Contributing Guide — AI guidelines](../07-contributing-guide.md#guidelines-for-ai-contributors)
