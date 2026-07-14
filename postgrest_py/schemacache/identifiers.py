"""Identifier types — port of ``src/PostgREST/SchemaCache/Identifiers.hs``.

Haskell defines ``QualifiedIdentifier`` (a schema-qualified name like
``test.projects``) and the ``escapeIdent`` helper that safely quotes an
identifier for use in SQL. Identifier escaping is the security-critical core:
every table/column/schema name that comes from the URL path must be escaped
before it touches a query string, or we have a SQL-injection hole.

This module mirrors the data types and the ``escape_ident`` function. The full
Haskell module also has ``RelIdentifier``/``isAnyElement`` etc. — those arrive
with Phase 3 (SchemaCache) and Phase 4 (Plan, resource embedding).
"""

from __future__ import annotations

from dataclasses import dataclass

# Type aliases matching Haskell's ``type FieldName = Text`` etc.
Schema = str
TableName = str
FieldName = str


@dataclass(frozen=True)
class QualifiedIdentifier:
    """A schema-qualified database object name.

    Port of ``data QualifiedIdentifier = QualifiedIdentifier Schema TableName``.
    ``qiName`` is the unqualified table/function name (Haskell's ``qiName``).
    """

    schema: Schema
    name: TableName

    @property
    def qi_name(self) -> TableName:
        return self.name


def escape_ident(name: str) -> str:
    """Safely quote an SQL identifier — port of ``escapeIdent``.

    Wraps the name in double quotes and doubles any embedded ``"`` (the standard
    PostgreSQL identifier-escaping rule). This is what makes it safe to splice a
    user-controlled table/column name into a query string: the result can only
    denote a single identifier, never break out into SQL syntax.

    >>> escape_ident("projects")
    '"projects"'
    >>> escape_ident('weird"name')
    '"weird""name"'
    """
    return '"' + name.replace('"', '""') + '"'


def from_qualified_identifier(qi: "QualifiedIdentifier") -> str:
    """Render a ``QualifiedIdentifier`` as escaped ``"schema"."name"`` SQL text.

    Convenience matching how ``Plan/QueryBuilder`` composes ``fromF``.
    """
    return f"{escape_ident(qi.schema)}.{escape_ident(qi.name)}"


#: Short alias used throughout the query SQL builders (matches Haskell's ``fromQi``).
from_qualified = from_qualified_identifier


__all__ = [
    "FieldName",
    "QualifiedIdentifier",
    "Schema",
    "TableName",
    "escape_ident",
    "from_qualified",
    "from_qualified_identifier",
]