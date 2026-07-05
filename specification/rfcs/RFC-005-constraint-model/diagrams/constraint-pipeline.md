# Constraint pipeline (RFC-005 context)

```mermaid
flowchart TB
    LLT[LLT\nIR-1]
    RSM[RSM\nIR-2]
    RSMo[RSMo\nIR-3]
    CM[Constraint Model\nRFC-005]
    RCM[Resolved Constraint Model\nRCM — IR-4]
    RES[Constraint Resolution\nimplementation]
    RT[Render Tree\nRFC-006]

    LLT --> CM
    RSM --> CM
    RSMo --> CM
    CM --> RCM
    RCM --> RES
    RES --> RT
```

RFC-005 owns the **Constraint Model** and **RCM** (semantic output only).

**Constraint Resolution** (solving) is **out of scope** — implementation satisfies RFC-005 semantics using any algorithm (Cassowary, Kiwi, SAT, etc.).

RCM MUST NOT mutate LLT, RSM, or RSMo.
