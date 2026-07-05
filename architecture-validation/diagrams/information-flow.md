# Information Flow Diagram

> **Validation 4** — Single annotated pipeline diagram.  
> **Status:** Complete (2026-07-05)

This is the **primary reference diagram** for the VDE compiler pipeline.

---

## Annotated pipeline

```mermaid
flowchart TB
    subgraph S1["Stage 1 — Document (RFC-001)"]
        DOC["Document JSON<br/>pages · containers · elements<br/>style · behavior · binding"]
    end

    subgraph NORM["Normalization"]
        NORM_OP["Apply defaults · validate schema"]
    end

    subgraph PAR["Parallel IR construction"]
        subgraph S2["Stage 2 — LLT (RFC-002)"]
            LLT["IR-1 Logical Layout Tree<br/>➕ hierarchy · flow · overlay layers"]
        end
        subgraph S3["Stage 3 — RSM (RFC-003)"]
            RSM["IR-2 Resolved Style Model<br/>➕ appearance · tokens · typography"]
        end
    end

    subgraph S4["Stage 4 — RSMo (RFC-004)"]
        RSMo["IR-3 Resolved Spatial Model<br/>➕ coordinate spaces · regions · stacking"]
    end

    subgraph S5["Stage 5 — RCM (RFC-005)"]
        RCM["IR-4 Resolved Constraint Model<br/>➕ relationships · domains · priority"]
    end

    subgraph SOLVE["Constraint Resolution (implementation)"]
        SOLVER["Satisfy constraints<br/>using author hints + RSMo anchors"]
    end

    subgraph S55["Stage 5.5 — RGM (proposed)"]
        RGM["Resolved Geometry Model<br/>➕ numeric rects · clips · transforms"]
    end

    subgraph BIND["Binding (RFC-009)"]
        BIND_OP["Evaluate expressions<br/>➕ resolved content"]
    end

    subgraph S6["Stage 7 — Render Model (RFC-006)"]
        RM["IR-6 Render Model<br/>➕ paint order · clips · compositing"]
    end

    subgraph S7["Backend Render Tree (NOT spec)"]
        BRT["Per renderer<br/>ReportLab · SVG · Canvas"]
    end

    subgraph S8["Stage 9 — Renderer (RFC-008)"]
        OUT["PDF · HTML · SVG · Canvas"]
    end

    DOC --> NORM_OP
    NORM_OP --> LLT
    NORM_OP --> RSM
    LLT --> RSMo
    RSM --> RSMo
    LLT --> RCM
    RSM --> RCM
    RSMo --> RCM
    RCM --> SOLVER
    SOLVER --> RGM
    LLT --> RGM
    RSM --> RM
    RSMo --> RM
    RCM --> RM
    RGM --> RM
    BIND_OP --> RM
    DOC -.-> BIND_OP
    RM --> BRT
    BRT --> OUT
```

---

## Annotation key

| Annotation | Meaning | Stages |
|------------|---------|--------|
| ➕ hierarchy | Container/element tree, flow order, overlay layers | LLT |
| ➕ appearance | Resolved colors, typography, borders | RSM |
| ➕ space | Coordinate spaces, regions, stacking, clips (declarative) | RSMo |
| ➕ relationships | Constraint vocabulary, domains, merge rules | RCM |
| ➕ geometry | Numeric positions and sizes | RGM |
| ➕ content | Bound field values | Binding → Render Model |
| ➕ render semantics | Paint order, opacity stack, repeat overlays | Render Model (IR-6) |

---

## Immutability boundary

Each IR box is **immutable** once produced. Downstream stages **read** prior IRs; they never mutate them.

```
Document (mutable in editor only)
    → immutable IR-1 … IR-5
    → Renderer (stateless transform)
```

---

## What this diagram does NOT show

- Pagination (RFC-010) — may insert page splits after RGM
- Plugin registry (RFC-007) — cross-cutting metadata
- Asset/font resolution (RFC-011/012) — at render prep
- Error accumulation — see [ARCHITECTURE_VALIDATION_REPORT.md §8](../ARCHITECTURE_VALIDATION_REPORT.md#8-error-propagation)

---

## ASCII reference (copy-paste friendly)

```
Document (RFC-001)
  │  identity, declarative layout/style/behavior/binding
  ▼
Normalization
  │
  ├──────────────────────┐
  ▼                      ▼
LLT (RFC-002)          RSM (RFC-003)
  │  + hierarchy         │  + appearance
  └──────────┬───────────┘
             ▼
         RSMo (RFC-004)
             │  + coordinate spaces, stacking
             ▼
         RCM (RFC-005)
             │  + constraint relationships
             ▼
    Constraint Resolution (impl)
             ▼
         RGM (proposed)
             │  + numeric geometry
             ▼
    Binding (RFC-009) ──► resolved content
             │
             ▼
    Render Model (RFC-006)     IR-6
         │
         ▼
    Backend Render Tree        (NOT spec)
         │
         ▼
    Renderer (RFC-008)
             ▼
           PDF / HTML / SVG
```
