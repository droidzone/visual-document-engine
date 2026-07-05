# Stage 3.5 — Style Catalog & Composition

> **Status:** ✅ Complete — **Accepted** · 🔒 Frozen  
> **Canonical precedence:** [`precedence.py`](../../implementations/reference-interpreter/src/vde/stages/rsm/precedence.py)

---

## Authorization

> Implement style catalog resolution and complete style composition exactly as RFC-003 §12–§14 specify — without themes, branding, runtime overrides, or geometry.

This is **RFC completion work**, not new architecture.

---

## Composition is not inheritance

| Mechanism | What it does |
|-----------|--------------|
| **Inheritance** (3.3) | Unset properties flow down the LLT parent chain |
| **Composition** (3.5) | Named layers merge at property granularity; higher layer wins |

Do not conflate them. Inheritance operates within the container chain; composition adds catalog and (when implemented) other RFC-003 layers.

---

## Frozen merge precedence

Once 3.5 ships, this order is **immutable**. Changing it is a breaking change for renderers and editors.

### Reference interpreter pipeline (effective order)

Property merge — lowest to highest precedence:

```text
1. Style catalog entry     (when style_ref / extensions.style_ref set)
2. Ancestor container chain (extensions.style, root → parent)   ← 3.3
3. Element inline style      (elements[].style)                   ← 3.2
```

Then, as a separate pass (not a merge layer):

```text
4. Token resolution          ({ "token": "..." } → { "value": "..." })   ← 3.4
```

Output: `resolved_style` with concrete values.

### RFC-003 §12 full layer model (normative)

| Order | Layer | 3.5 scope |
|-------|-------|-----------|
| 1 | Engine default | Defer or ADR |
| 2 | Theme style | **Out of scope** (theme RFC deferred) |
| 3 | Page style | Defer or ADR |
| 4 | Container style | ✅ 3.3 |
| 5 | Plugin default | Defer or ADR |
| 6 | Style catalog | **3.5 primary deliverable** |
| 7 | Element inline | ✅ 3.2/3.3 |

Layers marked defer require explicit ADR or closure-review sign-off. **Do not silently skip** — document each deferred layer in [RFC003_CLOSURE_REVIEW.md](./RFC003_CLOSURE_REVIEW.md).

---

## Scope

| In scope | Out of scope |
|----------|--------------|
| `extensions.style_catalog` convention | Theme document loading |
| `style_ref` / `extensions.style_ref` resolution | Branding / runtime overrides |
| Property-level catalog + inheritance + inline merge | RSMo / geometry |
| Catalog circular-ref detection (`STYLE_CIRCULAR_CATALOG_REF`) | RFC-004 |

---

## Conformance (planned)

| Case | Behavior |
|------|----------|
| catalog-only | Element with `style_ref`, no inline override |
| catalog + inline override | Catalog base, element wins per property |
| catalog + inheritance | Catalog + container chain |
| unknown catalog ref | `STYLE_UNKNOWN_CATALOG_REF` error |
| circular catalog ref | `STYLE_CIRCULAR_CATALOG_REF` error |
| duplicate catalog id | `STYLE_DUPLICATE_CATALOG_ID` error |

---

## Micro-milestone review

Use [MICRO_MILESTONE_REVIEW.md](./MICRO_MILESTONE_REVIEW.md) when complete. Do not expand the template.

---

## Related

- [RFC-003 §12–§14](../../specification/rfcs/RFC-003-style-model/)
- [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md)
