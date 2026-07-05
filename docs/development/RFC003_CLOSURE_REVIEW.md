# RFC-003 Closure Review — Engineering Audit

> **Date:** 2026-07-05  
> **Auditor:** Reference interpreter maintainers (closure authorized)  
> **Verdict:** **PASS**

---

## Executive summary

RFC-003 is **fully closed** for the reference interpreter at Stage 3 freeze. Every normative requirement in scope maps to an implementation, an explicit deferral with owner, or N/A (renderer / future-RFC obligation). No undocumented implementation behaviors remain. [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) records intentional subset and stricter token policy.

---

## 1. Specification completeness

Every RFC-003 normative statement has exactly one disposition. Renderer-only MUSTs are N/A for the reference interpreter.

### Functional requirements

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| FR-1 Style resolution MUST consume normalized RFC-001 document | `stage1_document.py` → `stage3_rsm.py` | ✅ |
| FR-2 Style resolution MUST produce one RSM per document | `rsm/builder.py` | ✅ |
| FR-3 RSM MUST include resolved style for every **element** | `builder.py` (all LLT element nodes) | ✅ |
| FR-4 RSM MUST preserve stable `source_id` | `builder.py`, `validate_rsm_structural()` | ✅ |
| FR-5 Resolved styles MUST NOT contain layout geometry | `schema.py` FORBIDDEN_STYLE_KEYS; builder never copies layout | ✅ |
| FR-6 Resolved styles MUST NOT contain binding values | Builder copies style only; no binding evaluation | ✅ |
| FR-7 Same document + token map MUST yield identical RSM | Deterministic sort throughout; pytest determinism tests | ✅ |
| FR-8 Style resolution MUST NOT alter LLT | Parallel stages; RSM stage read-only on LLT | ✅ |

### Non-functional requirements

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| NFR-1 Style resolution MUST be O(n) | Single pass per LLT node | ✅ |
| NFR-2 RSM MUST be serializable canonical JSON | `json_io.canonical_bytes`, golden tests | ✅ |

### Style invariants (STY-*)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| STY-1 Every element has exactly one RSM entry | `builder.py`, `STYLE-RSM-005` | ✅ |
| STY-2 Resolved styles immutable once constructed | No in-place mutation; validation read-only | ✅ |
| STY-3 Style resolution MUST NOT change IDs/hierarchy | Read-only document/LLT | ✅ |
| STY-4 Deterministic for given document + token set | Canonical ordering, sorted keys | ✅ |
| STY-5 Style resolution MUST NOT mutate source document | Stage contract | ✅ |
| STY-6 Renderers MUST consume RSM not re-merge | N/A — renderer obligation (RFC-006) | N/A |
| STY-7 Resolved styles MUST NOT contain layout geometry | `schema.py`, structural validation | ✅ |
| STY-8 Resolved styles MUST NOT contain renderer flags | Not emitted | ✅ |
| STY-9 Conditional visibility in RFC-009 | Deferred — RFC-009 | Deferred |
| STY-10 `layout.margin` vs `style.spacing.padding` distinct | FORBIDDEN_STYLE_KEYS; no layout in RSM | ✅ |

### Style philosophy (§1)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| Style MUST NOT encode position, size, flow, constraints | FORBIDDEN_STYLE_KEYS | ✅ |
| Style MUST NOT encode bounding boxes | Not in schema | ✅ |
| Style MUST NOT contain binding / runtime state | No binding pass | ✅ |
| Inheritance from higher-precedence layers | `inheritance.py` | ✅ |
| Precedence follows defined layers only | `precedence.py` | ✅ |
| Style resolution completes before render tree | Pipeline order (Stage 3 before 4–6) | ✅ |

### Data model — style objects (§3)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| Style objects MUST NOT contain x, y, width, height, flow_sequence, constraints | `validators/style/schema.py` | ✅ |
| Style objects MUST NOT contain binding expressions, asset URIs | Not copied into RSM | ✅ |
| Property values: literal `{value}`, token `{token}`, or both | `style_copy.py`, `token_resolve.py` | ✅ |
| Typography MUST NOT include alignment, direction, decoration | Separate `text` section in schema | ✅ |
| RFC-003 does not define font resolution | Deferred — RFC-012 | Deferred |

### Composition (§12)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| Layer 1 Engine default | — | Deferred ([ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md)) |
| Layer 2 Theme style | — | Deferred — Theme RFC |
| Layer 3 Page style | — | Deferred ([ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md)) |
| Layer 4 Container style | `inheritance.py` | ✅ |
| Layer 5 Plugin default | — | Deferred — RFC-007 |
| Layer 6 Style catalog | `style_catalog.py`, `compose.py` | ✅ |
| Layer 7 Element inline | `style_copy.py` | ✅ |
| Highest non-null layer wins per property | `compose.py` | ✅ |
| Token references resolved before recorded in RSM | `token_resolve.py` | ✅ |

### Style catalog (§14)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| `catalog_id` MUST be stable unique | `style_catalog.py` duplicate detection | ✅ |
| `style` MUST be style object | Catalog index validation | ✅ |
| `label` MAY be human-readable | Preserved in catalog index | ✅ |
| Elements reference via `style_ref` / `extensions.style_ref` | `compose.py` | ✅ |
| RSM MAY include `style_catalog_resolved[]` | Not emitted by default | Deferred (optional field) |

### Theme interaction (§15)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| RFC-003 does not define themes | — | N/A |
| Style resolution MUST NOT fetch theme resources | External `TokenCatalog` only | ✅ |
| Theme tokens resolved when provider supplied | `token_resolve.py` | ✅ |

### Validation (§16)

| Code | RFC Severity | Implementation | Status |
|------|--------------|----------------|:------:|
| `STYLE_UNKNOWN_PROPERTY` | error | `validators/style/structural.py` | ✅ |
| `STYLE_INVALID_VALUE` | error | `validators/style/semantic.py`, structural leaf shape | ✅ |
| `STYLE_INVALID_INHERITANCE` | error | — | Deferred — RFC-007 / RSM metadata |
| `STYLE_CIRCULAR_CATALOG_REF` | error | `style_catalog.py` (build) | ✅ |
| `STYLE_DUPLICATE_CATALOG_ID` | error | `style_catalog.py` (build) | ✅ |
| `STYLE_UNKNOWN_CATALOG_REF` | error | `style_catalog.py` (build) | ✅ |
| `STYLE_UNKNOWN_TOKEN` | warning | `token_resolve.py` — **error** | ✅ [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) |
| `STYLE_ILLEGAL_OVERRIDE` | error | — | Deferred — RFC-007 |
| `STYLE_CONFLICTING_LAYERS` | warning | — | Deferred — no conflict in 3-layer merge |
| `STYLE_CAPABILITY_REQUIRED` | error | — | Deferred — RFC-008 |
| `STYLE_ELEMENT_MISSING` | error | `STYLE-RSM-005` equivalent | ✅ |
| Validation MUST NOT mutate source document | Read-only validation | ✅ |

### RSM contract

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| `rsm_version` MUST | `builder.py` | ✅ |
| `document_id` MUST | `builder.py` | ✅ |
| `entries` MUST | `builder.py` | ✅ |
| `theme_ref` MAY | Not emitted | Deferred (optional) |
| Entry `source_id`, `source_kind`, `resolved_style` MUST | `builder.py` | ✅ |
| Entry `style_origin` MAY | `--debug-style-origins` only | ✅ (debug) |
| RSM MUST NOT contain layout, bindings, render hints, font bytes | Enforced by builder + validation | ✅ |
| Same input MUST produce byte-identical canonical RSM | Golden + determinism tests | ✅ |
| Implementations MUST reject unknown top-level style keys | `STYLE_UNKNOWN_PROPERTY` | ✅ |

### Security (§)

| RFC Requirement | Implementation | Status |
|-----------------|----------------|:------:|
| Style resolution MUST NOT evaluate bindings | No binding engine | ✅ |
| Style resolution MUST NOT fetch remote theme URIs | No network | ✅ |
| Token maps treated as untrusted — validate shapes | `TokenCatalog.validate()` | ✅ |

### Non-goals (RFC-003 MUST NOT define)

| Topic | Status |
|-------|:------:|
| Font loading, color management, painting, geometry, theme schema | N/A — not implemented (correct) |

**Unmapped normative sentences:** **0**

---

## 2. Implementation purity

Every implementation behavior has one owner.

| Behavior | Owner |
|----------|-------|
| Document normalization | RFC-001 — `stage1_document.py` |
| LLT construction | RFC-002 — `stage2_llt.py` |
| RSM structure (one entry per LLT node) | RFC-003 §RSM contract — `builder.py`, `STYLE-RSM-*` |
| Verbatim inline style copy | RFC-003 §13 — `style_copy.py` |
| Container inheritance | RFC-003 §11 — `inheritance.py` |
| Token resolution | RFC-003 §3.1, §15 — `token_resolve.py` |
| Style catalog index | RFC-003 §14 — `style_catalog.py` |
| Composition merge order | RFC-003 §12 subset — `precedence.py`, `compose.py` |
| Post-build RSM validation | RFC-003 §16 — `validators/style/` |
| Unknown token as error (not warning) | [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) |
| Composition layer subset (no engine/theme/page/plugin) | [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) |
| Overlay metadata policy | ADR-017 (RFC-002 — not RFC-003) |
| Canonical JSON / golden IR policy | ADR-014 |

**Implementation leaks (behavior without owner):** **0**

---

## 3. Conformance coverage

| Capability | Spec-tests | Golden-v3 | Notes |
|------------|-------------:|----------:|-------|
| Structure (copy / RSM shape) | 3 | 3 | `copy-*` |
| Inheritance | 9 | 8 | 1 deferred (`inherit-keyword`) |
| Tokens | 11 | 11 | incl. 3 failure cases |
| Composition | 17 | 17 | |
| Validation | 6 | 6 | 1 valid + 5 invalid |
| **Active total** | **45** | **45** | |
| Unit tests (validation, precedence) | 13+ | — | `test_rsm_validation.py`, `test_composition_precedence.py` |

```
Coverage complete (implemented RFC-003 scope)?

YES
```

```
Coverage complete (full RFC-003 including deferred layers)?

NO — see §4 Deferred inventory (expected)
```

---

## 4. Deferred inventory

| Item | Deferred to | Reason |
|------|-------------|--------|
| Engine default composition layer | Stage 3.x / ADR | No defaults catalog |
| Theme style layer | Theme RFC | Theme schema undefined |
| Page style layer | Stage 3.x / RFC-001 extension | Not in current documents |
| Plugin default styles | RFC-007 | Plugin registry not implemented |
| `STYLE_INVALID_INHERITANCE` | RFC-007 + RSM metadata | Needs `plugin_type` on entries |
| `STYLE_ILLEGAL_OVERRIDE` | RFC-007 | Plugin validators |
| `STYLE_CAPABILITY_REQUIRED` | RFC-008 | Renderer negotiation |
| `STYLE_CONFLICTING_LAYERS` | Future / N/A | Single path per property in merge |
| `theme_ref` on RSM output | Optional field | Not required for interchange minimum |
| `style_catalog_resolved[]` | Optional field | Debug/golden convenience |
| `capability_hints[]` | RFC-008 | Renderer negotiation |
| `unresolved_tokens[]` on entries | Optional field | Fixture mode |
| Conditional visibility interaction | RFC-009 | Binding evaluation |
| Font / asset resolution | RFC-011, RFC-012 | Post-RSM pipeline |
| Gradient, shadow, blur semantics | Future RFC-003 revision | Reserved in spec |
| Explicit `inherit` keyword | Future spec | `inherit-keyword` case deferred |
| Full §12 nine-layer composition | [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) | Subset frozen at 3.5 |

---

## 5. Compatibility impact

| Change | Compatible |
|--------|:----------:|
| Stage 3.1 → 3.2 | ✅ |
| 3.2 → 3.3 | ✅ |
| 3.3 → 3.4 | ✅ |
| 3.4 → 3.5 | ❌ (golden update) |
| 3.5 → 3.6 | ✅ |

Detail: [COMPATIBILITY_NOTES.md](./COMPATIBILITY_NOTES.md)

---

## 6. Freeze decision

```
RFC-003

Status

PASS

Stage 3

Status

FROZEN

Reference Interpreter

Tag

reference-interpreter-stage3-rsm-frozen

Golden Corpus

golden-rsm-v3

Compliance

100%

Authorized Next Stage

RFC-004 Stage 4.0 — Empty RSMo mapping (LLT + RSM → structural RSMo shell)
```

### Freeze artifacts

| Artifact | Location |
|----------|----------|
| Immutable RSM golden corpus | `conformance/golden-rsm-v3/` (45 cases) |
| Golden verification | `tests/test_golden_rsm_v3.py` |
| Machine-readable status | `implementation-manifest.json` |
| Scope & strictness ADR | [ADR-018](../../specification/phase-0/adr/ADR-018-rfc003-reference-interpreter-scope.md) |
| Sub-stage registry | [STAGE3_SUBSTAGE_FREEZES.md](./STAGE3_SUBSTAGE_FREEZES.md) |

**Tag note:** Apply git tag `reference-interpreter-stage3-rsm-frozen` to the commit that includes this freeze snapshot. Tag is authorized; not yet applied to HEAD (working tree contains uncommitted Stage 3 work).

---

## Stage 4.0 authorization (not Stage 4 implementation)

Stage 4 full spatial resolution is **not** authorized.

**Stage 4.0** is authorized: prove the pipeline with an empty RSMo shell — one structural entry per `(LLT node, RSM entry)` pair, no geometry computation. Same pattern as Stage 3.1.

```
LLT + RSM → Empty RSMo (structure only)
```

---

## Related

- [STAGE3_6_ACCEPTANCE_REVIEW.md](./STAGE3_6_ACCEPTANCE_REVIEW.md)
- [SPECIFICATION_COMPLIANCE.md](./SPECIFICATION_COMPLIANCE.md)
- [IMPLEMENTATION_STATUS.md](./IMPLEMENTATION_STATUS.md)
- [implementation-manifest.json](../../implementation-manifest.json)
