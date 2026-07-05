"""
Canonical composition precedence — single source of truth (Stage 3.5+).

Every module, test, and document MUST reference this table — never duplicate layer order.
"""

from __future__ import annotations

from typing import Final

# Property merge layers: lowest → highest precedence (RFC-003 §12 subset).
COMPOSITION_MERGE_LAYERS: Final[tuple[str, ...]] = (
    "catalog",
    "inherited",
    "inline",
)

# Applied after merge; not a merge layer (Stage 3.4 token pass).
TOKEN_RESOLUTION_PASS: Final[str] = "token"

LAYER_DISPLAY_NAMES: Final[dict[str, str]] = {
    "catalog": "Catalog",
    "inherited": "Inherited",
    "inline": "Inline",
    "token": "Token",
}


def merge_layer_order() -> tuple[str, ...]:
    """Return ordered merge layer ids (deterministic)."""
    return COMPOSITION_MERGE_LAYERS


def layer_display_name(layer_id: str) -> str:
    if layer_id.startswith("inherited:"):
        return LAYER_DISPLAY_NAMES["inherited"]
    return LAYER_DISPLAY_NAMES.get(layer_id, layer_id)
