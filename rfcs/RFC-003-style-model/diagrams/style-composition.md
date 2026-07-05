# Style composition (precedence)

Lower layers are overridden by higher layers. Within a layer, explicit values override inherited values.

```mermaid
flowchart TB
    DEF[Engine default style]
    THEME[Theme style\nvia theme_ref tokens]
    PAGE[Page style\nif declared]
    CONT[Container style\ninheritance context]
    PLUGIN[Plugin default style\nper plugin_type]
    CAT[Style catalog entry\nif style_ref set]
    ELEM[Element inline style\nRFC-001 style section]
    RES[Resolved style\nRSM entry]

    DEF --> THEME
    THEME --> PAGE
    PAGE --> CONT
    CONT --> PLUGIN
    PLUGIN --> CAT
    CAT --> ELEM
    ELEM --> RES
```

**Merge semantics:** For each style property, the highest-precedence layer that declares a non-null value wins. Token references are resolved against the theme token provider (undefined here) before merge completes.

**Not defined here:** merge algorithms, token lookup, or numeric computation.
