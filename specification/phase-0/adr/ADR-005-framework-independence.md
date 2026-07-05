# ADR-005: Framework Independence of Core Engine

## Status

Accepted

## Context

The current visual builder is embedded in:

- **vuemyopip** (Vue 3) for editing
- **myappointments** (Django) for storage and PDF
- **ReportLab** for all layout and drawing

This coupling blocks open-source adoption, headless rendering in non-Django services, and editor framework choice.

## Decision

The **VDE core** (`vde-core`, `vde-js` shared model) has **zero dependencies** on:

- Web frameworks (Django, Flask, FastAPI)
- UI frameworks (Vue, React, Svelte)
- Renderers (ReportLab, WeasyPrint, browser Canvas)

Integration happens only through **adapters** (Phase 7) and **render plugins** (Phase 5+):

```
Host App → Adapter → VDE Core Public API → Render Plugin → Output
                ↑
           Editor Adapter (Vue/React)
```

Security evaluation for bindings and plugins (RFC-014) applies at core boundaries, not delegated to Django.

## Consequences

**Positive:**

- Core publishable as standalone PyPI/npm packages
- CI tests core on every commit without Django/Vue installed
- FastAPI, CLI, and cloud render workers are first-class

**Negative:**

- Some convenience APIs must be duplicated in adapters (auth, file upload)
- MyOPIP-specific paths remain in myappointments until adapter migration

**Neutral:**

- Development monorepo may contain all packages; import linters enforce boundaries

## Related

- [Project Vision](../01-project-vision.md)
- [Repository Structure](../06-repository-structure.md)
- [Non-Goals: Single-host coupling](../08-non-goals.md#technical-exclusions)
- RFC-015 Adapters (Phase 1)
