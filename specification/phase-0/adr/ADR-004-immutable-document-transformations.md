# ADR-004: Immutable Document Transformations

## Status

Accepted

## Context

Config merge in MyOPIP (`apply_visual_layout_to_config`, deep merge of overrides) mutates dicts in place through the PDF pipeline. This makes it difficult to:

- Reason about intermediate state
- Replay or diff pipeline stages
- Run validation without side effects
- Support collaborative editing with predictable merges

## Decision

Every pipeline stage produces a **new immutable object** and never modifies its input:

```
Document₀ → validate → Report
Document₀ → migrate → Document₁
Document₁ → normalize → Document₂
…
LayoutGraph → render_tree_gen → RenderTree (immutable)
```

- Validation is read-only (returns `ValidationReport` only).
- Editors emit **commands** (RFC-013) that produce new document revisions, not in-place patches to shared state in the engine.

Internal implementation may use persistent data structures or copy-on-write for efficiency, but the public contract is immutability.

## Consequences

**Positive:**

- Deterministic debugging: any stage output can be snapshotted
- Safe parallel read of documents during render
- Clear ownership of mutations at editor/adapter boundary only

**Negative:**

- Memory overhead for large documents (mitigate with structural sharing)
- Refactor away from in-place dict patterns in migrated MyOPIP code

**Neutral:**

- Adapters may still deep-merge host config for storage; merge completes **before** entering VDE core pipeline

## Related

- [Design Philosophy: Immutable transformations](../02-design-philosophy.md#6-immutable-transformations)
- RFC-001 Schema, RFC-013 History (Phase 1)
- [ADR-005: Framework independence](./ADR-005-framework-independence.md)
