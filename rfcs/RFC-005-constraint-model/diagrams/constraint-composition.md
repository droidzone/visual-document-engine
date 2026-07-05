# Constraint composition

```mermaid
flowchart TB
    C1[Constraint A\nrequired]
    C2[Constraint B\npreferred]
    C3[Constraint C\noptional]
    SET[Constraint Set]
    RCM[Resolved Constraint Model\nRCM]

    C1 --> SET
    C2 --> SET
    C3 --> SET
    SET --> RCM
```

Composition produces a **constraint set** — not a geometric solution.

Conflict semantics (§15) determine which constraints coexist; resolution algorithms are implementation.
