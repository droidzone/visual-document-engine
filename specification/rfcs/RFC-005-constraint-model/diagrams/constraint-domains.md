# Constraint domains

```mermaid
flowchart TB
    ROOT[Constraint Domains]
    ROOT --> SPAT[Spatial Domain]
    ROOT --> STRU[Structural Domain]
    ROOT --> VIS[Visual Domain]
    ROOT --> DOC[Document Domain]
    ROOT --> INT[Interaction Domain]

    SPAT --> POS[Position]
    SPAT --> SIZE[Size]
    SPAT --> ALIGN[Alignment]

    STRU --> PC[Parent / Child]
    STRU --> CONT[Containment]
    STRU --> ORD[Ordering]

    VIS --> VISB[Visibility — reserved]
    VIS --> LAY[Layering — reserved]

    DOC --> PAGE[Page]
    DOC --> SECT[Section — reserved]
    DOC --> REG[Region / spatial token]

    INT --> SEL[Selection]
    INT --> LOCK[Locking]
    INT --> EDIT[Editing — reserved]
```

Every constraint declares exactly one **domain** and one **category** (§4). Domains prevent a flat unbounded namespace.
