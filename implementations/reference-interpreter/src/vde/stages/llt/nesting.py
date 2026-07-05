"""Legal container nesting matrix (RFC-002 §9)."""

from __future__ import annotations

CONTAINER_KINDS = frozenset({"absolute", "flow", "overlay", "grid", "flex"})

# Parent kind -> allowed child container kinds
ALLOWED_CHILD_CONTAINERS: dict[str, frozenset[str]] = {
    "absolute": frozenset({"absolute", "flow", "overlay", "grid", "flex"}),
    "flow": frozenset({"absolute", "flow", "grid", "flex"}),
    "overlay": frozenset({"absolute"}),
    "grid": frozenset({"absolute", "flow", "grid", "flex"}),
    "flex": frozenset({"absolute", "flow", "grid", "flex"}),
}


def is_nesting_allowed(parent_kind: str, child_kind: str) -> bool:
    return child_kind in ALLOWED_CHILD_CONTAINERS.get(parent_kind, frozenset())
