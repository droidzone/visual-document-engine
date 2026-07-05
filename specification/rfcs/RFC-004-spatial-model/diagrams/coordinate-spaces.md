# Coordinate space hierarchy (RFC-004)

```mermaid
flowchart TB
    WORLD[World Space]
    DOC[Document Space]
    PAGE[Page Space]
    CONT[Container Space]
    LOCAL[Local Space]
    XFORM[Transformed Space]
    VIEW[Viewport Space]

    WORLD --> DOC
    DOC --> PAGE
    PAGE --> CONT
    CONT --> LOCAL
    LOCAL --> XFORM
    XFORM --> VIEW
```

Each space has a stable **spatial identity** (`space_id`). Transforms reference spaces, not object instances.

See [spatial-pipeline.md](./spatial-pipeline.md) for pipeline placement.
