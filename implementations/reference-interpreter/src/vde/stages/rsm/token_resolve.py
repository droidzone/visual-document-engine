"""Stage 3.4 — resolve style token references in RSM resolved_style trees."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any

from vde.diagnostics import Diagnostic
from vde.tokens.catalog import TokenCatalog, TokenCycleError, UnknownTokenError


@dataclass
class TokenResolveResult:
    style: dict[str, Any]
    tokens_resolved: int = 0
    referenced_tokens: set[str] = field(default_factory=set)
    diagnostics: list[Diagnostic] = field(default_factory=list)
    provenance: dict[str, Any] | None = None


def resolve_style_tokens(
    style: dict[str, Any],
    catalog: TokenCatalog,
    *,
    debug_provenance: bool = False,
    path_prefix: str = "$",
) -> TokenResolveResult:
    """Replace token leaves with concrete values. Never mutates input."""
    referenced: set[str] = set()
    diagnostics: list[Diagnostic] = []
    provenance_flat: dict[tuple[str, ...], list[str]] = {}
    resolved_count = 0

    def walk(value: Any, path: tuple[str, ...], json_path: str) -> Any:
        nonlocal resolved_count
        if isinstance(value, dict):
            token_name = value.get("token")
            if isinstance(token_name, str):
                referenced.add(token_name)
                try:
                    literal, chain = catalog.resolve(token_name)
                except UnknownTokenError:
                    diagnostics.append(
                        _style_error(
                            "STYLE_UNKNOWN_TOKEN",
                            f"Unknown style token '{token_name}'",
                            path=json_path,
                        )
                    )
                    return copy.deepcopy(value)
                except TokenCycleError as exc:
                    diagnostics.append(
                        _style_error("STYLE_TOKEN_CYCLE", str(exc), path=json_path)
                    )
                    return copy.deepcopy(value)
                resolved_count += 1
                if debug_provenance:
                    provenance_flat[path] = _format_provenance_chain(chain, catalog)
                return {"value": literal}
            if "value" in value and len(value) == 1:
                return copy.deepcopy(value)
            rebuilt: dict[str, Any] = {}
            for key in sorted(value.keys()):
                if key == "token":
                    continue
                child_path = (*path, key)
                child_json = f"{json_path}.{key}"
                rebuilt[key] = walk(value[key], child_path, child_json)
            return rebuilt
        if isinstance(value, list):
            return [walk(item, path, f"{json_path}[{index}]") for index, item in enumerate(value)]
        return copy.deepcopy(value)

    resolved_style = walk(style, (), path_prefix)
    provenance = _unflatten_provenance(provenance_flat) if debug_provenance and provenance_flat else None
    return TokenResolveResult(
        style=resolved_style if isinstance(resolved_style, dict) else {},
        tokens_resolved=resolved_count,
        referenced_tokens=referenced,
        diagnostics=diagnostics,
        provenance=provenance,
    )


def collect_token_references(style: Any) -> set[str]:
    """Collect token names referenced in a style tree."""
    found: set[str] = set()

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            token_name = value.get("token")
            if isinstance(token_name, str):
                found.add(token_name)
            for key, child in value.items():
                if key != "token":
                    walk(child)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(style)
    return found


def _format_provenance_chain(chain: tuple[str, ...], catalog: TokenCatalog) -> list[str]:
    steps = list(chain)
    if catalog.source:
        steps.append(catalog.source)
    return steps


def _unflatten_provenance(flat: dict[tuple[str, ...], list[str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for path in sorted(flat.keys()):
        cursor = result
        for part in path[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[path[-1]] = flat[path]
    return result


def _style_error(code: str, message: str, *, path: str) -> Diagnostic:
    return Diagnostic(
        category="style",
        code=code,
        severity="error",
        message=message,
        location={"path": path, "pipeline_stage": "rsm"},
    )
