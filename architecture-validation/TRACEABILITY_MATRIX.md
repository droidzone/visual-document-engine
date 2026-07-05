# Traceability Matrix

> **Validation 5** — Where each property exists across pipeline stages.  
> **Status:** Complete (2026-07-05)  
> **Legend:** YES = present in stage output · PARTIAL = referenced or derived · NO = not in that IR · ERR = error if missing when required

## Properties traced

### `font_size`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | PARTIAL | `elements[].style.typography.font_size` — author override (often empty → theme) |
| LLT | NO | Layout tree has no appearance |
| RSM | **YES** | `resolved_style.typography.font_size` — composed with theme |
| RSMo | NO | Spatial only |
| RCM | NO | Constraints only |
| RGM | NO | Geometry only |
| Render Tree | **YES** | Copied from RSM into draw nodes |

**Leak check:** ✅ No leak — single resolver (RFC-003), single consumer path to Render Tree.

---

### `x` position (numeric)

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `elements[].layout.position.x` — author intent |
| LLT | NO | Logical only |
| RSM | NO | Appearance only |
| RSMo | PARTIAL | Region anchors may reference logical placement, not numeric x |
| RCM | PARTIAL | Constraint operands may reference `anchor.x` |
| RGM | **YES** | Resolved `bounds.x` |
| Render Tree | **YES** | Final draw position from RGM |

**Leak check:** ✅ Author x (RFC-001) → resolved x (RGM). RSMo/RCM hold relationships, not competing numeric owners.

---

### `margins`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | Page `layout.margin`; element `layout.margin` |
| LLT | NO | |
| RSM | PARTIAL | Padding in style may interact; margin is layout |
| RSMo | PARTIAL | Inset regions may derive from margin declarations |
| RCM | PARTIAL | `inside` constraints reference margin boxes |
| RGM | **YES** | Resolved content box vs margin box |
| Render Tree | **YES** | Effective layout rects |

**Leak check:** ✅ RFC-001 declares; RGM resolves. Style padding (RFC-003) distinct from layout margin.

---

### `z_index` / stacking

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `elements[].layout.z_index` |
| LLT | PARTIAL | Overlay layer ordering in tree |
| RSM | NO | |
| RSMo | **YES** | Stacking context, paint order hints |
| RCM | NO | |
| RGM | PARTIAL | Order may affect overlap rects |
| Render Tree | **YES** | Definitive paint order |

**Leak check:** ✅ Document author value → RSMo semantics → Render Tree order. No duplicate resolution.

---

### `opacity`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | PARTIAL | `style.opacity` if set |
| LLT | NO | |
| RSM | **YES** | `resolved_style.opacity` |
| RSMo | NO | |
| RCM | NO | |
| RGM | NO | |
| Render Tree | **YES** | Compositing attribute |

**Leak check:** ✅ Owned by RFC-003 end-to-end.

---

### `group` (selection group)

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `groups[]`; `behavior.selection.primary_group_id` |
| LLT | NO | Groups are not layout hierarchy |
| RSM | NO | |
| RSMo | NO | |
| RCM | PARTIAL | Group constraints possible (future) |
| RGM | NO | |
| Render Tree | NO | Editor concern; not rendered |

**Leak check:** ✅ Correctly excluded from render pipeline. Intentional drop at LLT boundary.

---

### `page`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `pages[]`, `elements[].page_id` |
| LLT | **YES** | Page-scoped roots in tree |
| RSM | PARTIAL | Page-level style if defined |
| RSMo | **YES** | Page coordinate space in `spaces[]` |
| RCM | PARTIAL | Page-scoped constraint domains |
| RGM | **YES** | Page bounds |
| Render Tree | **YES** | Page partitions in output |

**Leak check:** ✅ RFC-001 identity preserved through LLT; spatial page space in RSMo.

---

### `plugin` / `plugin_type`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `elements[].plugin_type`, plugin payload |
| LLT | **YES** | Node carries `plugin_type` / `source_id` |
| RSM | PARTIAL | Plugin default styles merged in RSM |
| RSMo | PARTIAL | Plugin spatial defaults |
| RCM | PARTIAL | Plugin constraint extensions |
| RGM | PARTIAL | Plugin intrinsic sizing hints |
| Render Tree | **YES** | Content node type for renderer adapter |

**Leak check:** ✅ Plugin identity traceable via `source_id` throughout.

---

### `binding`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `elements[].binding` — expressions, conditions |
| LLT | NO | Not layout structure |
| RSM | NO | |
| RSMo | NO | |
| RCM | PARTIAL | Visibility may affect constraint activation |
| RGM | NO | |
| Render Tree | **YES** | Resolved bound content (RFC-009) |

**Leak check:** ✅ Binding evaluated late (pre-Render Tree). Declaration stays in Document only — correct.

---

### `constraint`

| Stage | Present | Location / notes |
|-------|---------|------------------|
| Document | **YES** | `elements[].layout.constraints[]` |
| LLT | NO | |
| RSM | NO | |
| RSMo | PARTIAL | Spatial anchors referenced by constraints |
| RCM | **YES** | Composed constraint set |
| RGM | NO | Replaced by satisfied geometry |
| Render Tree | NO | Relationships consumed, not carried |

**Leak check:** ✅ Intentional lifecycle — constraints exist until geometry resolution.

---

## Summary matrix

| Property | Doc | LLT | RSM | RSMo | RCM | RGM | RT |
|----------|:---:|:---:|:---:|:----:|:---:|:---:|:--:|
| font_size | P | — | **Y** | — | — | — | **Y** |
| x position | **Y** | — | — | P | P | **Y** | **Y** |
| margins | **Y** | — | P | P | P | **Y** | **Y** |
| z_index | **Y** | P | — | **Y** | — | P | **Y** |
| opacity | P | — | **Y** | — | — | — | **Y** |
| group | **Y** | — | — | — | P | — | — |
| page | **Y** | **Y** | P | **Y** | P | **Y** | **Y** |
| plugin | **Y** | **Y** | P | P | P | P | **Y** |
| binding | **Y** | — | — | — | P | — | **Y** |
| constraint | **Y** | — | — | P | **Y** | — | — |

**Y** = YES · **P** = PARTIAL · **—** = NO

## Gaps requiring RFC-006 follow-up

| Gap | Follow-up |
|-----|-----------|
| RGM schema not normative | Define in RFC-006 or RFC-016 per ADR-012 |
| Binding evaluation timing | RFC-009 must specify pre-Render Tree contract |
| Group constraints | Optional RFC-005 extension via RFC-007 |

## Conclusion

No architectural leaks found. All properties have a clear primary owner and a documented lifecycle across stages.
