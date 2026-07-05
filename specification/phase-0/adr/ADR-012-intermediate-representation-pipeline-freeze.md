# ADR-012: Intermediate Representation Pipeline and Architecture Freeze

## Status

Accepted

## Context

RFC-001 through RFC-005 define a compiler-style pipeline with layered ownership:

- **LLT** owns hierarchy (RFC-002)
- **RSM** annotates appearance (RFC-003)
- **RSMo** annotates space (RFC-004)
- **RCM** annotates relationships (RFC-005)

Architecture review rated the design 10/10 for ownership boundaries. The project is no longer exploratory documentation — it is a **platform specification**.

Two refinements were adopted:

1. Rename **IDR** (Intermediate Document Representation) to **IR** (Intermediate Representation) — post-LLT artifacts represent semantic program state, not documents.
2. Acknowledge a likely **Resolved Geometry Model (RGM)** between RCM and Render Tree — rectangles, positions, clips, resolved transforms are neither constraints nor paint commands.

RFC numbers 001–015 are **fixed** ([RFC Index](../../rfcs/README.md)). RGM MUST NOT force renumbering of RFC-006 Render Tree.

## Decision

### 1. Intermediate Representations (IRs)

The canonical pipeline IRs are:

| IR | Artifact | RFC | Role |
|----|----------|-----|------|
| IR-1 | LLT | RFC-002 | Hierarchy (tree) |
| IR-2 | RSM | RFC-003 | Appearance annotation |
| IR-3 | RSMo | RFC-004 | Space annotation |
| IR-4 | RCM | RFC-005 | Constraint annotation |
| IR-5 | Render Tree | RFC-006 | Draw list (planned) |

**Proposed IR-4.5 (non-normative until ADR-013+):** **Resolved Geometry Model (RGM)** — numeric/renderer-independent geometry (rectangles, transforms, clips) produced by constraint resolution, consumed by Render Tree. May be:

- Absorbed into RFC-006 if Render Tree naturally includes geometry, or
- Assigned a new RFC number (RFC-016+) if implementation proves a distinct layer is required.

No RFC renumbering without explicit ADR.

### 2. Architecture freeze

1. **Phase 0** remains frozen (ADR-011).
2. **RFC-001 through RFC-005** are **Accepted** and frozen. Semantic changes REQUIRE ADR.
3. **RFC-006+** execute the frozen architecture; they MUST NOT redefine IR-1–4 ownership.
4. Further architectural evolution happens **only through ADRs**, not ad hoc RFC edits.

### 3. Terminology

- Use **IR** and **IR-n**, not IDR.
- **RSM** = Resolved Style Model; **RSMo** = Resolved Spatial Model; **RCM** = Resolved Constraint Model — distinct abbreviations.

## Alternatives

| Alternative | Why not chosen |
|-------------|----------------|
| Keep "IDR" | "Document" misleading after LLT; compiler analogy prefers IR |
| Renumber RFC-006/007 for RGM | Fixed RFC index; disruption outweighs benefit |
| Skip RGM concept | Renderers need geometry; constraints ≠ rectangles |
| Continue architecture exploration | Foundation sufficient; shift to execution and prototypes |

## Consequences

**Positive:** Stable platform spec; clear IR debugging vocabulary; room for RGM without pipeline churn.

**Negative:** RGM placement deferred — RFC-006 authoring must explicitly decide geometry vs paint split.

**Neutral:** Architecture Consistency Review §2 complete; prototype validation becomes priority.

## References

- [Architecture Consistency Review](../../ARCHITECTURE_CONSISTENCY_REVIEW.md)
- [RFC Index](../../rfcs/README.md)
- ADR-011 Phase 0 Freeze
- ADR-006 Layered Pipeline
