# Container kinds (logical roles)

```mermaid
flowchart TB
    PAGE[Page root container\nabsolute]
    PAGE --> OH[overlay container\nlayer: header]
    PAGE --> OW[overlay container\nlayer: watermark]
    PAGE --> FLOW[flow container]
    PAGE --> OF[overlay container\nlayer: footer]

    OH --> OE1[overlay element]
    OW --> OE2[overlay element]
    OF --> OE3[overlay element]

    FLOW --> FE1[flow element]
    FLOW --> FC[flow container nested]
    FC --> FE2[flow element]
```

Multiple **overlay** **containers** are sibling **overlay layers** under the page root — not nested overlays. Overlay and flow are mutually exclusive at the **element** level (`layout_participation`).

Painting order among overlay layers is RFC-006; RFC-002 defines logical layer existence only.
