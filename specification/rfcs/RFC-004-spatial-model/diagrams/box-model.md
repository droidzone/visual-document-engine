# Box model (logical regions)

```mermaid
flowchart TB
    subgraph regions [Spatial regions — inner to outer]
        CONTENT[Content box]
        PAD[Padding box]
        BORDER[Border box]
        MARGIN[Margin box]
        CLIP[Clip box]
        FRAME[Frame / border box alias]
        BOUNDS[Bounds — union of logical extents]
    end

    CONTENT --> PAD
    PAD --> BORDER
    BORDER --> MARGIN
    CLIP -.-> BORDER
    BOUNDS -.-> MARGIN
```

| Region | Owner | Source |
|--------|-------|--------|
| Content box | RFC-004 spatial | Intrinsic content extent |
| Padding box | RFC-004 + RSM | `style.spacing.padding` |
| Margin box | RFC-004 + RFC-001 | `layout.margin` |
| Clip box | RFC-004 | Overflow / clip declarations |
| Frame | RFC-004 | Layout position + size shell |

Regions are logical — numeric extents assigned during spatial resolution implementation, not in this RFC.
