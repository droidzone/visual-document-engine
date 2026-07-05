# ADR-009: Versioned Document Schema

## Status

Accepted

## Context

Saved documents outlive application releases. MyOPIP `visual_layout` has no explicit schema version, making safe evolution difficult.

## Decision

1. Every **document** MUST include `schema_version` (semver string).
2. Every schema change MUST ship with a deterministic **migration** (N → N+1).
3. Core MUST support reading all versions within current MAJOR via migration chain.
4. Compatibility rules follow [Compatibility Policy](../12-compatibility-policy.md).

RFC-001 Document Schema MUST define v1.0.0 fields and migration from MyOPIP `visual_layout` as `0.x` legacy input.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Implicit "latest only" | Breaks saved themes |
| Major-only migrations | Too coarse for additive fields |

## Consequences

**Positive:** Long-lived documents; clear upgrade path from MyOPIP.

**Negative:** Migration module maintenance burden.

## References

- [Engine Invariants](../10-engine-invariants.md)
- [Compatibility Policy](../12-compatibility-policy.md)
- RFC-001 Document Schema
