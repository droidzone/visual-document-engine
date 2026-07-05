# Style object sections (logical)

```mermaid
flowchart LR
    SO[Style Object]
    SO --> TYPO[typography\nRFC-001: font]
    SO --> TEXT[text]
    SO --> COLOR[color]
    SO --> BG[background]
    SO --> BORDER[border]
    SO --> SPACE[spacing]
    SO --> FX[effects]
    SO --> VIS[visibility]
    SO --> XFORM[transform]
    SO --> EXT[extensions]
```

## Typography vs Text

**Typography** (`style.font` in RFC-001) — font identity and metrics:

- family, size, weight, stretch, style, line_height

**Text** (`style.text`) — text layout and writing-system semantics:

- alignment, direction, decoration, transform, overflow, whitespace, letter_spacing, word_spacing

Typography answers *which font*. Text answers *how text behaves* (RTL, CJK, justification, vertical text — future RFC-004/012).

**Style tokens** may replace literal values in any section.
