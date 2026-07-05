# Render Model Pipeline

> RFC-006 § Architecture — compiler termination at IR-6

```mermaid
flowchart TB
    DOC["Document<br/>RFC-001"]
    LLT["IR-1 LLT<br/>RFC-002"]
    RSM["IR-2 RSM<br/>RFC-003"]
    RSMo["IR-3 RSMo<br/>RFC-004"]
    RCM["IR-4 RCM<br/>RFC-005"]
    SOLVE["Constraint Resolution<br/>(implementation)"]
    RGM["IR-5 RGM<br/>embedded in RM §6"]
    BIND["Binding Evaluation<br/>RFC-009"]
    RM["IR-6 Render Model<br/>RFC-006"]
    BRT["Backend Render Tree<br/>(NOT spec)"]
    REN["Renderer<br/>RFC-008"]

    DOC --> LLT
    DOC --> RSM
    LLT --> RSMo
    RSM --> RSMo
    LLT --> RCM
    RSM --> RCM
    RSMo --> RCM
    RCM --> SOLVE
    SOLVE --> RGM
    DOC --> BIND
    LLT --> RM
    RSM --> RM
    RSMo --> RM
    RCM --> RM
    RGM --> RM
    BIND --> RM
    RM --> BRT
    BRT --> REN
```

## Composition rule

```
Render Model = compose(LLT, RSM, RSMo, RCM, RGM, bound_content)
```

RFC-006 defines IR-6 only. No layout algorithms. No constraint solving. No backend commands.
