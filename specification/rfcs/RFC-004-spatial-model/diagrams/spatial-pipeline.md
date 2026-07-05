# Spatial pipeline (RFC-004 context)

```mermaid
flowchart TB
    LLT[Logical Layout Tree\nRFC-002 — IR-1]
    RSM[Resolved Style Model\nRFC-003 — IR-2]
    SPAT[Spatial Resolution\nRFC-004]
    RSMo[Resolved Spatial Model\nRSMo — IR-3]
    CON[Constraint Resolution\nRFC-005]
    RT[Render Tree\nRFC-006]

    LLT --> SPAT
    RSM -.-> SPAT
    SPAT --> RSMo
    RSMo --> CON
    CON --> RT
```

RFC-004 owns **Spatial Resolution** and the **Resolved Spatial Model (RSMo)**.

The **LLT owns hierarchy**. RSMo **annotates** that hierarchy with spaces, transforms, clips, and regions — it does not replace the layout tree.

See [Intermediate Representations](../../../ARCHITECTURE_CONSISTENCY_REVIEW.md#intermediate-representations-irs).
