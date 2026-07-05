"""Shared helpers for cross-IR contract tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

REPO_ROOT = Path(__file__).resolve().parents[4]


def discover_document_sources() -> list[Path]:
    """Collect source.json paths from frozen corpora and document spec-tests."""
    roots = [
        REPO_ROOT / "conformance" / "golden-v1",
        REPO_ROOT / "conformance" / "golden-rsm-v3" / "cases",
        REPO_ROOT / "conformance" / "spec-tests" / "document",
        REPO_ROOT / "conformance" / "spec-tests" / "containers",
        REPO_ROOT / "conformance" / "spec-tests" / "ordering",
        REPO_ROOT / "conformance" / "spec-tests" / "migration",
    ]
    seen: set[Path] = set()
    sources: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("source.json")):
            resolved = path.resolve()
            if resolved in seen:
                continue
            manifest = path.parent / "manifest.json"
            if manifest.exists():
                import json

                data = json.loads(manifest.read_text(encoding="utf-8"))
                if data.get("expect_failure") or data.get("status") == "deferred":
                    continue
            seen.add(resolved)
            sources.append(path)
    return sources


def document_object_ids(document: dict[str, Any]) -> tuple[set[str], set[str], str | None]:
    """Return (container_ids, element_ids, document_id) from a normalized document."""
    containers: set[str] = set()
    elements: set[str] = set()
    for item in document.get("containers", []) or []:
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            containers.add(item["id"])
    for item in document.get("elements", []) or []:
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            elements.add(item["id"])
    doc_id = document.get("document_id")
    return containers, elements, doc_id if isinstance(doc_id, str) else None


def llt_node_keys(llt: dict[str, Any]) -> set[tuple[str, str]]:
    from vde.stages.llt.walk import walk_llt_nodes

    return {(n["source_id"], n["source_kind"]) for n in walk_llt_nodes(llt)}


def rsm_entry_keys(rsm: dict[str, Any]) -> set[tuple[str, str]]:
    entries = rsm.get("entries")
    if not isinstance(entries, list):
        return set()
    keys: set[tuple[str, str]] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        source_id = entry.get("source_id")
        source_kind = entry.get("source_kind")
        if isinstance(source_id, str) and isinstance(source_kind, str):
            keys.add((source_id, source_kind))
    return keys


def reachable_container_ids(document: dict[str, Any]) -> set[str]:
    """Containers reachable from page roots (same reachability rule as LLT builder)."""
    containers, _, _ = document_object_ids(document)
    pages = document.get("pages", [])
    if not isinstance(pages, list):
        return set()

    by_id: dict[str, dict[str, Any]] = {}
    for item in document.get("containers", []) or []:
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            by_id[item["id"]] = item

    reachable: set[str] = set()

    def walk(container_id: str, visited: set[str]) -> None:
        if container_id in visited or container_id not in by_id:
            return
        visited.add(container_id)
        reachable.add(container_id)
        container = by_id[container_id]
        for child_id in container.get("child_container_ids", []) or []:
            if isinstance(child_id, str):
                walk(child_id, visited)

    for page in pages:
        if not isinstance(page, dict):
            continue
        root_id = page.get("root_container_id")
        if isinstance(root_id, str):
            walk(root_id, set())

    return reachable & containers
