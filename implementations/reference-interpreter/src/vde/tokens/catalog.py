"""External style token catalog — Stage 3.4 symbol resolver."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any

from vde.diagnostics import Diagnostic


@dataclass
class TokenCatalog:
    """Immutable token catalog loaded from an external resource."""

    catalog_id: str
    source: str | None
    tokens: dict[str, dict[str, Any]]
    _resolved_cache: dict[str, tuple[str, tuple[str, ...]]] = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TokenCatalog:
        if not isinstance(data, dict):
            raise ValueError("Token catalog MUST be an object")
        tokens = data.get("tokens")
        if not isinstance(tokens, dict):
            raise ValueError("Token catalog missing tokens object")
        normalized: dict[str, dict[str, Any]] = {}
        for name, definition in tokens.items():
            if not isinstance(name, str) or not isinstance(definition, dict):
                continue
            normalized[name] = copy.deepcopy(definition)
        return cls(
            catalog_id=str(data.get("catalog_id", "anonymous")),
            source=data.get("source") if isinstance(data.get("source"), str) else None,
            tokens=normalized,
        )

    def validate(self) -> list[Diagnostic]:
        """Validate catalog graph: unknown aliases, cycles, duplicate definitions."""
        diagnostics: list[Diagnostic] = []
        seen: set[str] = set()
        for name in self.tokens:
            if name in seen:
                diagnostics.append(
                    _token_error(
                        "STYLE_DUPLICATE_TOKEN",
                        f"Duplicate token definition '{name}'",
                        path=f"$.tokens.{name}",
                    )
                )
            seen.add(name)

        for name, definition in self.tokens.items():
            alias = definition.get("token")
            if isinstance(alias, str) and alias not in self.tokens:
                diagnostics.append(
                    _token_error(
                        "STYLE_UNKNOWN_TOKEN",
                        f"Token '{name}' references unknown token '{alias}'",
                        path=f"$.tokens.{name}.token",
                    )
                )
            if "value" not in definition and not isinstance(alias, str):
                diagnostics.append(
                    _token_error(
                        "STYLE_UNKNOWN_TOKEN",
                        f"Token '{name}' MUST declare value or token alias",
                        path=f"$.tokens.{name}",
                    )
                )

        for name in self.tokens:
            try:
                self._resolve_chain(name)
            except TokenCycleError as exc:
                diagnostics.append(
                    _token_error(
                        "STYLE_TOKEN_CYCLE",
                        str(exc),
                        path=f"$.tokens.{name}",
                    )
                )
            except UnknownTokenError as exc:
                diagnostics.append(
                    _token_error(
                        "STYLE_UNKNOWN_TOKEN",
                        str(exc),
                        path=f"$.tokens.{name}",
                    )
                )
        return diagnostics

    def resolve(self, token_name: str) -> tuple[str, tuple[str, ...]]:
        """Resolve token name to literal value and provenance chain (root → leaf)."""
        if token_name not in self.tokens:
            raise UnknownTokenError(token_name)
        value, chain = self._resolve_chain(token_name)
        return value, chain

    def unused_tokens(self, referenced: set[str]) -> list[str]:
        return sorted(name for name in self.tokens if name not in referenced)

    def _resolve_chain(self, token_name: str, visiting: tuple[str, ...] = ()) -> tuple[str, tuple[str, ...]]:
        if token_name in self._resolved_cache:
            return self._resolved_cache[token_name]
        if token_name in visiting:
            raise TokenCycleError(f"Token cycle detected: {' → '.join((*visiting, token_name))}")
        if token_name not in self.tokens:
            raise UnknownTokenError(token_name)
        definition = self.tokens[token_name]
        alias = definition.get("token")
        if isinstance(alias, str):
            alias_value, alias_chain = self._resolve_chain(alias, (*visiting, token_name))
            chain = (*alias_chain, token_name)
            result = (alias_value, chain)
            self._resolved_cache[token_name] = result
            return result
        value = definition.get("value")
        if value is None:
            raise UnknownTokenError(token_name)
        result = (str(value), (token_name,))
        self._resolved_cache[token_name] = result
        return result


class UnknownTokenError(Exception):
    def __init__(self, token_name: str) -> None:
        self.token_name = token_name
        super().__init__(f"Unknown token '{token_name}'")


class TokenCycleError(Exception):
    pass


def _token_error(code: str, message: str, *, path: str) -> Diagnostic:
    return Diagnostic(
        category="style",
        code=code,
        severity="error",
        message=message,
        location={"path": path, "pipeline_stage": "rsm"},
    )
