# Specification Lifecycle

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

Defines document maturity for **RFCs**, **ADRs**, and **Phase 0** foundation documents. Contributors MUST understand lifecycle stage before citing or implementing a spec.

---

## Lifecycle stages

```
Draft
  ↓
Review
  ↓
Accepted
  ↓
Implemented
  ↓
Verified
  ↓
Frozen
  ↓
Superseded
```

| Stage | Meaning | Who acts |
|-------|---------|----------|
| **Draft** | Work in progress; incomplete; open questions remain | Author |
| **Review** | Complete draft; awaiting architecture review | Reviewers |
| **Accepted** | Approved for implementation; API stable enough to build | Architecture lead |
| **Implemented** | Code merged matching spec | Engineers |
| **Verified** | Tests pass; golden outputs match; invariants checked | CI + reviewers |
| **Frozen** | No changes except errata via ADR; reference truth | Maintainers |
| **Superseded** | Replaced by newer document; kept for history | Maintainers |

Not every document reaches **Frozen** (e.g. Draft RFCs may jump to Superseded without implementation).

---

## Applies to RFCs

| Stage | RFC requirements |
|-------|------------------|
| Draft | Template filled; Open Questions unchecked |
| Review | All template sections complete; terminology links to Glossary |
| Accepted | Open Questions resolved; linked from IMPLEMENTATION_ROADMAP |
| Implemented | PR merged; RFC header `Status: Implemented` |
| Verified | Test plan executed; golden/snapshot tests in CI |
| Frozen | No spec changes without new RFC superseding |
| Superseded | `Superseded by: RFC-NNN` header; old RFC read-only |

**Implementation gate:** Code MUST NOT merge against Draft RFCs. Accepted required.

Reserved RFC numbers: [RFC Index](../rfcs/README.md).

---

## Applies to ADRs

| Stage | ADR requirements |
|-------|------------------|
| Proposed | Maps to **Draft** / **Review** |
| Accepted | Decision recorded; indexed in [09-adr-index.md](./09-adr-index.md) |
| Implemented | N/A (ADRs are decisions, not code) — skip or mark N/A |
| Verified | N/A — consequences observed in subsequent RFCs |
| Frozen | Foundational ADRs (001–011) frozen at Phase 0 v1.0 |
| Deprecated / Superseded | New ADR linked |

---

## Applies to Phase 0 documents

Phase 0 v1.0 documents (00–16) are **Frozen** per [ADR-011](./adr/ADR-011-phase-0-foundation-freeze.md).

| Action | Process |
|--------|---------|
| Typo / clarity errata | PR + note in CHANGELOG; no version bump |
| Semantic change | ADR + Phase 0 version bump (1.0 → 1.1) |
| New Phase 0 document | ADR + version bump; update README index |

---

## Reference implementation vs production

See [Reference Implementation](./14-reference-implementation.md):

| Stage | Reference impl | Production impl |
|-------|----------------|-----------------|
| Accepted RFC | MAY begin | MUST NOT begin until RFC Verified |
| Verified | MUST demonstrate correctness | MAY begin optimization |
| Frozen spec | Reference frozen with spec | Production iterates within compat policy |

---

## Related

- [Contributing Guide](./07-contributing-guide.md)
- [Compatibility Policy](./12-compatibility-policy.md)
- [RFC Index](../rfcs/README.md)
