# Coordinate conversion (conceptual)

Conversion direction: from **child** space toward **ancestor** spaces.

```
Local Space
    ↓  (element / container local transform)
Container Space
    ↓  (container placement transform)
Page Space
    ↓  (page offset within document)
Document Space
    ↓  (document placement — multi-document future)
World Space
```

**Viewport Space** is the visible subset of Page (or Document) space after viewport/clipping declaration — used for editor preview and partial render.

RFC-004 defines conversion **semantics** only. Matrices and numeric conversion belong to implementation.

Each conversion step references `space_id` identities, not object IDs.
