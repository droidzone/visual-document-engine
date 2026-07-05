"""RFC-001 document type aliases."""

from typing import Any

DocumentDict = dict[str, Any]
NormalizedDocument = dict[str, Any]

REQUIRED_TOP_LEVEL_FIELDS = (
    "schema_version",
    "document_id",
    "document_version",
    "metadata",
    "theme_ref",
    "variables",
    "assets",
    "pages",
    "containers",
    "elements",
    "groups",
)
