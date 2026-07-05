"""RFC-003 style property schema for RSM validation (Stage 3.6)."""

from __future__ import annotations

# Top-level style sections and allowed property keys (RFC-003 §3–§9 subset).
STYLE_SECTIONS: dict[str, frozenset[str]] = {
    "font": frozenset({"family", "family_ref", "size", "weight", "stretch", "style", "line_height"}),
    "text": frozenset(
        {
            "align",
            "direction",
            "decoration",
            "transform",
            "overflow",
            "whitespace",
            "letter_spacing",
            "word_spacing",
        }
    ),
    "color": frozenset({"foreground", "background"}),
    "border": frozenset({"width", "style", "color", "radius", "top", "right", "bottom", "left"}),
    "background": frozenset({"color", "image_ref"}),
    "spacing": frozenset({"padding", "margin", "inset", "outset"}),
    "effects": frozenset({"opacity", "shadow", "blur", "filter"}),
    "visibility": frozenset({"mode", "hidden"}),
    "transform": frozenset({"rotate", "scale", "translate"}),
}

# Keys that MUST NOT appear in style objects (RFC-003 §3).
FORBIDDEN_STYLE_KEYS: frozenset[str] = frozenset(
    {"x", "y", "width", "height", "flow_sequence", "constraints", "style_ref"}
)

FONT_WEIGHTS: frozenset[str] = frozenset({"normal", "bold", "100", "200", "300", "400", "500", "600", "700", "800", "900"})
