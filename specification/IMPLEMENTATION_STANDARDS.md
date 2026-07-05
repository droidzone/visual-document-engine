# VDE Implementation Standards

> **Status:** Normative for alternate implementations  
> **Introduced:** Reference Interpreter v0.3.1 (2026-07-05)  
> **Authority:** Complements [Phase 0](./phase-0/README.md) and [RFCs](./rfcs/README.md) — does not replace them

RFCs define **what** the compiler must do. These standards define **how independent implementations produce comparable artifacts**: byte-identical IRs, stable diagnostics, and auditable conformance claims.

The reference interpreter (Python) is one implementation. These documents are **language-neutral**.

---

## Standards

| Document | Purpose |
|----------|---------|
| [IR_SERIALIZATION.md](./IR_SERIALIZATION.md) | Canonical JSON — byte-identical IR across languages |
| [DIAGNOSTIC_STANDARD.md](./DIAGNOSTIC_STANDARD.md) | Diagnostic shape, ordering, frozen error codes |
| [CONFORMANCE_STANDARD.md](./CONFORMANCE_STANDARD.md) | Conformance levels and pass criteria |
| [VERSIONING_STANDARD.md](./VERSIONING_STANDARD.md) | Specification, interpreter, IR, stage, and golden versions |
| [COMPATIBILITY_STANDARD.md](./COMPATIBILITY_STANDARD.md) | Semver rules for schemas, goldens, and diagnostics |

---

## Relationship to other artifacts

```
Specification (RFCs)          ← semantic truth
        ↓
Implementation Standards      ← this directory (interchange + process)
        ↓
Reference Interpreter         ← Python proof implementation
        ↓
Reference Compliance Kit      ← ../reference-compliance-kit/ (runnable verification)
        ↓
Third-party implementations   ← Rust, Go, Java, C#, …
```

---

## Related

- [CONFORMANCE.md](./CONFORMANCE.md) — high-level conformance model
- [phase-0/15-error-model.md](./phase-0/15-error-model.md) — Phase 0 error structure (superseded in detail by DIAGNOSTIC_STANDARD)
- [phase-0/12-compatibility-policy.md](./phase-0/12-compatibility-policy.md) — ecosystem compatibility (superseded in detail by COMPATIBILITY_STANDARD)
- [../docs/development/IR_CONTRACTS.md](../docs/development/IR_CONTRACTS.md) — stage transition contracts
- [../implementation-manifest.json](../implementation-manifest.json) — machine-readable release status
