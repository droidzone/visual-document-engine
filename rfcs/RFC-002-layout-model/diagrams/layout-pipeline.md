# Layout pipeline (RFC-002 context)

```mermaid
flowchart TB
    DOC[Document JSON\nRFC-001]
    NORM[Normalized Document\nnormalization layer]
    LLM[Logical Layout Model\nRFC-002 output]
    GEO[Geometry Engine\nRFC-004]
    RT[Render Tree\nRFC-006]

    DOC --> NORM
    NORM --> LLM
    LLM --> GEO
    GEO --> RT
```

RFC-002 owns the **Logical Layout Model** box only.
