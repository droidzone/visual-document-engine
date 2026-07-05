"""Token catalog unit tests."""

from __future__ import annotations

from vde.tokens.catalog import TokenCatalog


def test_token_catalog_resolves_alias_chain() -> None:
    catalog = TokenCatalog.from_dict(
        {
            "catalog_id": "test",
            "tokens": {
                "PrimaryText": {"token": "BodyText"},
                "BodyText": {"value": "#111111"},
            },
        }
    )
    assert not catalog.validate()
    value, chain = catalog.resolve("PrimaryText")
    assert value == "#111111"
    assert chain == ("BodyText", "PrimaryText")


def test_token_catalog_detects_cycle() -> None:
    catalog = TokenCatalog.from_dict(
        {
            "catalog_id": "test",
            "tokens": {
                "TokenA": {"token": "TokenB"},
                "TokenB": {"token": "TokenA"},
            },
        }
    )
    issues = catalog.validate()
    assert any(i.code == "STYLE_TOKEN_CYCLE" for i in issues)


def test_token_catalog_detects_unknown_alias() -> None:
    catalog = TokenCatalog.from_dict(
        {
            "catalog_id": "test",
            "tokens": {"Broken": {"token": "Missing"}},
        }
    )
    issues = catalog.validate()
    assert any(i.code == "STYLE_UNKNOWN_TOKEN" for i in issues)


def test_token_catalog_unused_tokens() -> None:
    catalog = TokenCatalog.from_dict(
        {
            "catalog_id": "test",
            "tokens": {
                "Used": {"value": "x"},
                "Unused": {"value": "y"},
            },
        }
    )
    assert catalog.unused_tokens({"Used"}) == ["Unused"]
