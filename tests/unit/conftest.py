"""Unit-test scaffolding — inline builders for schema-cache + request records.

These fixtures let pure-function unit tests (sql_fragment, read_builder, plan,
error, mutate/call builders) run **without a database**. They construct the
same dataclasses the pipeline produces, so the unit tests exercise the real
code paths with hand-built inputs.

Mirrors the Haskell spec helpers that build AppConfig + SchemaCache inline.
"""

from __future__ import annotations

import pytest

from postgrest_py.config import AppConfig
from postgrest_py.schemacache import Column, SchemaCache, Table
from postgrest_py.schemacache.identifiers import QualifiedIdentifier
from postgrest_py.schemacache.relationship import Cardinality, Relationship


# ---------------------------------------------------------------------------
# AppConfig — minimal config for unit tests (no env, no DB).
# ---------------------------------------------------------------------------

@pytest.fixture
def conf() -> AppConfig:
    """A minimal AppConfig with sensible defaults for unit tests."""
    return AppConfig(
        db_uri="postgresql://x",
        db_schemas=["test"],
        db_anon_role="anon",
        db_config=False,
        log_level="error",
    )


# ---------------------------------------------------------------------------
# Column / Table / SchemaCache builders.
# ---------------------------------------------------------------------------

def make_column(name: str, coltype: str = "text", nullable: bool = True, **kw) -> Column:
    """Build a Column (port of ``data Column``) for unit tests."""
    return Column(name=name, coltype=coltype, nullable=nullable, **kw)


def make_table(schema: str, name: str, columns: list[Column], pk: list[str] | None = None,
               is_view: bool = False, **kw) -> Table:
    """Build a Table (port of ``data Table``) for unit tests."""
    qi = QualifiedIdentifier(schema=schema, name=name)
    return Table(
        qi=qi,
        columns=columns,
        pk_cols=pk or [],
        table_is_view=is_view,
        **kw,
    )


def make_relationship(
    constraint_name: str,
    source: QualifiedIdentifier,
    target: QualifiedIdentifier,
    columns: list[tuple[str, str]],
    cardinality: Cardinality = Cardinality.M2O,
) -> Relationship:
    """Build a Relationship (port of ``data Relationship``) for unit tests."""
    return Relationship(
        rel_name=constraint_name,
        constraint_name=constraint_name,
        rel_table=source,
        rel_foreign_table=target,
        rel_columns=columns,
        cardinality=cardinality,
    )


def make_scache(tables: list[Table], relationships: list[Relationship] | None = None) -> SchemaCache:
    """Build a SchemaCache from a list of Tables + Relationships.

    Indexes relationships both ways (by_source / by_target) as the real
    ``query_schema_cache`` does, so the plan resolver can find them.
    """
    sc = SchemaCache()
    for t in tables:
        sc.tables[t.qi] = t
    for rel in relationships or []:
        sc.relationships_by_source.setdefault(rel.rel_table, []).append(rel)
        # reverse direction: O2M from the foreign table back to the owner
        from copy import deepcopy
        rev = deepcopy(rel)
        rev.cardinality = Cardinality.O2M if rel.cardinality is Cardinality.M2O else Cardinality.M2O
        rev.rel_table = rel.rel_foreign_table
        rev.rel_foreign_table = rel.rel_table
        rev.rel_columns = [(fc, oc) for oc, fc in rel.rel_columns]
        sc.relationships_by_target.setdefault(rel.rel_foreign_table, []).append(rev)
        sc.relationships_by_source.setdefault(rev.rel_table, []).append(rev)
    return sc


# ---------------------------------------------------------------------------
# Common test schema — mirrors the spec fixture's projects/clients relationship.
# ---------------------------------------------------------------------------

@pytest.fixture
def projects_table() -> Table:
    """The ``test.projects`` table from the spec fixtures."""
    return make_table(
        "test", "projects",
        [
            make_column("id", "integer", nullable=False),
            make_column("name", "text"),
            make_column("client_id", "integer"),
        ],
        pk=["id"],
    )


@pytest.fixture
def clients_table() -> Table:
    """The ``test.clients`` table from the spec fixtures."""
    return make_table(
        "test", "clients",
        [
            make_column("id", "integer", nullable=False),
            make_column("name", "text"),
        ],
        pk=["id"],
    )


@pytest.fixture
def projects_clients_rel(projects_table, clients_table) -> Relationship:
    """FK: projects.client_id → clients.id (M2O from projects' side)."""
    return make_relationship(
        "projects_client_id_fkey",
        QualifiedIdentifier("test", "projects"),
        QualifiedIdentifier("test", "clients"),
        [("client_id", "id")],
        Cardinality.M2O,
    )


@pytest.fixture
def scache(projects_table, clients_table, projects_clients_rel) -> SchemaCache:
    """A SchemaCache with projects + clients + their FK relationship."""
    return make_scache([projects_table, clients_table], [projects_clients_rel])