"""Count objects in a normalized RFC-001 document."""

from __future__ import annotations

from typing import Any


def count_document_objects(document: dict[str, Any]) -> dict[str, int]:
    pages = document.get("pages", [])
    containers = document.get("containers", [])
    elements = document.get("elements", [])
    return {
        "pages": len(pages) if isinstance(pages, list) else 0,
        "containers": len(containers) if isinstance(containers, list) else 0,
        "elements": len(elements) if isinstance(elements, list) else 0,
    }
