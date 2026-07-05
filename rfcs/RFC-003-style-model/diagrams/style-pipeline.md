# Style pipeline (RFC-003 context)

```mermaid
flowchart TB
    DOC[Document JSON\nRFC-001]
    NORM[Normalized Document\nnormalization layer]
    RSM[Style Resolution\nRFC-003 output]
    LLT[Logical Layout Tree\nRFC-002]
    GEO[Spatial Model\nRFC-004]
    RT[Render Tree\nRFC-006]

    DOC --> NORM
    NORM --> RSM
    NORM --> LLT
    LLT --> GEO
    RSM --> RT
    GEO --> RT
```

RFC-003 owns **Style Resolution** only.

The **LLT** owns hierarchy. The **RSM** owns appearance. They are independent artifacts merged at render-tree generation (RFC-006).

Style resolution and layout construction (RFC-002) MAY run in parallel after normalization.

Style resolution MUST NOT alter layout structure (LLT shape).
