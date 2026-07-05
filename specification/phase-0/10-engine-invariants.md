# Engine Invariants

> **Version:** Phase 0 v1.0  
> **Status:** Frozen — changes require ADR approval

Invariants are assumptions **every subsystem MAY rely on**. Violating an invariant is a critical bug, not an edge case. RFCs MUST NOT contradict these without a superseding ADR.

Normative language: [00-engineering-principles.md](./00-engineering-principles.md).

---

## Document invariants

1. Every **document** MUST declare a `schema_version`.
2. Every **document** MUST have a stable document UUID (`document_id`).
3. Every **document** MUST be processable without host-application context (prescription, billing, etc.) except via **binding** data supplied at render time.
4. Input **document** JSON MUST NOT be mutated by any core pipeline stage.
5. **Document** JSON MUST NOT contain runtime-resolved values, renderer instructions, or framework-specific fields.

---

## Page invariants

6. Every **page** MUST declare width, height, and **coordinate space**.
7. Every **page** MUST belong to exactly one document.
8. Page order in a document MUST be total and stable (explicit list or deterministic generation rules in RFC-010).

---

## Element invariants

9. Every **element** MUST have a globally unique `id` within its document.
10. Every **element** MUST reference exactly one registered **plugin** type.
11. Every **element** MUST belong to exactly one **page** (or one **container** on a page; container membership implies page membership).
12. Every **element** MUST have a `layout` section; `style`, `behavior`, and `binding` MAY inherit from **theme** or plugin defaults after **normalization**.
13. Element `id` MUST NOT change across **migration** (IDs are stable identifiers).

---

## Group and container invariants

14. Every **group** MUST reference existing element IDs only.
15. **Group** membership MUST NOT create cycles in the element tree.
16. Every **container** MUST declare its layout mode (flow, overlay region, grid, etc.) in Accepted RFC-002.

---

## Pipeline invariants

17. **Validation** MUST NOT mutate the document.
18. **Migration** MUST be deterministic: same input version and document bytes → same output document.
19. **Normalization** MUST produce a fully populated internal model without rendering.
20. **Data binding** MUST NOT perform layout or rendering.
21. **Constraint solver** MUST detect and report cycles and impossible constraints before layout proceeds.
22. **Layout engine** MUST NOT invoke renderers or emit device-specific operators.
23. **Render tree generator** MUST produce an immutable tree; renderers MUST NOT read raw document JSON.

---

## Render tree invariants

24. Every **render tree** node MUST have exactly one parent, except the synthetic document root.
25. Every **render tree** node MUST declare a **bounding box** in a known **coordinate space**.
26. The **render tree** MUST be immutable once handed to a **renderer**.
27. **Renderer** MUST NOT mutate the render tree or input document.
28. **Renderer** MUST NOT compute layout (no reflow, no pagination decisions).

---

## Plugin invariants

29. Every element type MUST be registered by exactly one **plugin** at a given version.
30. Unknown plugin types MUST fail **validation**, not fail at render time.
31. **Plugin** metadata MUST be sufficient to generate property editors without core hardcoding.

---

## Theme invariants

32. **Theme** MUST NOT contain element positions or page geometry.
33. **Layout** MUST NOT contain theme token definitions (colours, font families) except explicit per-element overrides in `style`.

---

## History invariants (RFC-013)

34. Editor **commands** MUST be reversible (undo/redo) when applied to document state.
35. Command application MUST produce new document revisions, not in-place mutation of shared engine state.

---

## Verification

Each invariant SHOULD map to at least one unit test or validation rule once Phase 4 begins. Invariant tests live in `tests/invariants/` (see [Repository Structure](./06-repository-structure.md)).

---

## Related

- [Engineering Principles](./00-engineering-principles.md)
- [ADR-001: Render Tree](./adr/ADR-001-render-tree-intermediate-representation.md)
- [ADR-004: Immutable transformations](./adr/ADR-004-immutable-document-transformations.md)
