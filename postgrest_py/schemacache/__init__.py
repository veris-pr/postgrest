"""Schema cache (minimal) — port of ``src/PostgREST/SchemaCache.hs``.

The schema cache is PostgREST's in-memory map of the exposed database: tables,
columns (with types), foreign-key relationships, functions, etc. It is queried
once at startup (and reloaded on LISTEN/NOTIFY — Phase 10) and is what makes
resource embedding and column-aware SELECT possible.

This is the **Phase 0/2 slice**: tables + columns with their PostgreSQL types
and nullability, queried from ``pg_catalog`` (``pg_attribute`` +
``format_type``) — enough to build ``SELECT col1, col2, ...`` and to cast
filter values faithfully (``$1::text::<coltype>``). Phase 3 ports the full
module (relationships, routines, representations, media handlers, timezones,
PKs) using the same ``pg_catalog`` queries ``SchemaCache.hs`` uses.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..config import AppConfig
from ..schemacache.identifiers import FieldName, QualifiedIdentifier, Schema
from ..schemacache.relationship import Cardinality, Junction, Relationship
from ..schemacache.routine import RetKind, Routine, RoutineParam


@dataclass
class Column:
    """A cached column — port of ``data Column`` in ``SchemaCache/Table.hs``.

    ``coltype`` is ``pg_catalog.format_type(atttypid, atttypmod)`` (e.g.
    ``"integer"``, ``"text"``); safe to splice into a cast
    (``$1::text::coltype``). The remaining fields mirror the Haskell record
    for ``dump-schema`` JSON parity.
    """

    name: FieldName  # ``colName``
    coltype: str  # ``colType`` — formatted type
    nullable: bool = True  # ``colNullable``
    col_description: str | None = None  # ``colDescription``
    col_nominal_type: str = ""  # ``colNominalType`` — base type (domains unwound)
    col_max_len: int | None = None  # ``colMaxLen`` — atttypmod for char types
    col_default: str | None = None  # ``colDefault`` — pretty-printed default expr
    col_enum: list[str] = field(default_factory=list)  # ``colEnum`` — enum values


@dataclass
class Table:
    """A cached table/view — port of ``data Table`` in ``SchemaCache/Table.hs``."""

    qi: QualifiedIdentifier
    columns: list[Column] = field(default_factory=list)
    pk_cols: list[FieldName] = field(default_factory=list)  # ``tablePKCols``
    table_description: str | None = None  # ``tableDescription``
    table_is_view: bool = False  # ``tableIsView``
    table_insertable: bool = True  # ``tableInsertable``
    table_updatable: bool = True  # ``tableUpdatable``
    table_deletable: bool = True  # ``tableDeletable``

    @property
    def table_schema(self) -> str:
        return self.qi.schema

    @property
    def table_name(self) -> str:
        return self.qi.name

    def column(self, name: str) -> Column | None:
        for c in self.columns:
            if c.name == name:
                return c
        return None


@dataclass
class SchemaCache:
    """In-memory schema map — slice of ``data SchemaCache``."""

    tables: dict[QualifiedIdentifier, Table] = field(default_factory=dict)
    routines: dict[QualifiedIdentifier, list[Routine]] = field(default_factory=dict)
    # FK relationships, indexed both ways for embed resolution:
    # by_source[owner] → rels FROM owner (M2O, to-one); by_target[ref] → rels TO ref (reverse = O2M, to-many).
    relationships_by_source: dict[QualifiedIdentifier, list[Relationship]] = field(default_factory=dict)
    relationships_by_target: dict[QualifiedIdentifier, list[Relationship]] = field(default_factory=dict)
    # ``dbTimezones`` — sorted list of timezone names from ``pg_timezone_names``
    # (port of ``TimezoneNames``; used by ``dump-schema``).
    timezones: list[str] = field(default_factory=list)


def _ret_kind(ret_type: str, typtype: str) -> RetKind:
    if ret_type == "void":
        return RetKind.VOID
    if typtype == "c":
        return RetKind.COMPOSITE
    if typtype in ("b", "e", "d"):
        return RetKind.SCALAR
    return RetKind.OTHER


async def query_schema_cache(conf: AppConfig, pool) -> SchemaCache:
    """Load the (minimal) schema cache — port of ``querySchemaCache``.

    Queries ``pg_catalog.pg_attribute`` (joined to ``pg_class``/``pg_namespace``)
    for every column of every table/view in the configured ``db_schemas``,
    grouped into ``Table`` records in column order (``attnum``).
    """
    schemas: list[str] = list(conf.db_schemas)
    # Tables from pg_class LEFT JOINed to pg_attribute so zero-column tables
    # (e.g. io fixtures' ``projects``) are still cached (with empty columns).
    col_rows = await pool.fetch(
        """
        SELECT
          n.nspname AS table_schema,
          c.relname AS table_name,
          c.relkind AS relkind,
          col_desc.description AS table_description,
          a.attname AS column_name,
          pg_catalog.format_type(a.atttypid, a.atttypmod) AS coltype,
          format_type(bt.oid, NULL) AS nominal_type,
          NOT a.attnotnull AS nullable,
          CASE WHEN a.atthasdef THEN pg_get_expr(ad.adbin, ad.adrelid) END AS col_default,
          attr_desc.description AS col_description,
          CASE WHEN a.atttypmod >= 0 THEN a.atttypmod END AS col_max_len
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        LEFT JOIN pg_attribute a
          ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
        LEFT JOIN pg_type t ON t.oid = a.atttypid
        LEFT JOIN pg_type bt ON bt.oid = t.typbasetype
        LEFT JOIN pg_attrdef ad ON ad.adrelid = c.oid AND ad.adnum = a.attnum
        LEFT JOIN pg_description col_desc
          ON col_desc.objoid = c.oid AND col_desc.objsubid = 0 AND col_desc.classoid = 'pg_class'::regclass
        LEFT JOIN pg_description attr_desc
          ON attr_desc.objoid = c.oid AND attr_desc.objsubid = a.attnum AND attr_desc.classoid = 'pg_class'::regclass
        WHERE n.nspname = ANY($1::text[])
          AND c.relkind IN ('r','v','m','f','p')
        ORDER BY n.nspname, c.relname, a.attnum
        """,
        schemas,
    )
    pk_rows = await pool.fetch(
        """
        SELECT n.nspname AS table_schema, c.relname AS table_name,
               array_agg(a.attname ORDER BY k.ord) AS pk_cols
        FROM pg_constraint con
        JOIN pg_class c ON c.oid = con.conrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN unnest(con.conkey) WITH ORDINALITY AS k(attnum, ord) ON true
        JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.attnum
        WHERE con.contype = 'p' AND n.nspname = ANY($1::text[])
        GROUP BY n.nspname, c.relname
        """,
        schemas,
    )
    pk_map = {(r["table_schema"], r["table_name"]): list(r["pk_cols"]) for r in pk_rows}
    tables: dict[QualifiedIdentifier, Table] = {}
    for r in col_rows:
        qi = QualifiedIdentifier(schema=r["table_schema"], name=r["table_name"])
        tbl = tables.setdefault(qi, Table(qi=qi))
        is_view = r["relkind"] in ("v", "m")
        tbl.table_is_view = is_view
        tbl.table_description = r["table_description"]
        tbl.table_insertable = not is_view
        tbl.table_updatable = not is_view
        tbl.table_deletable = not is_view
        if r["column_name"] is not None:
            tbl.columns.append(
                Column(
                    name=r["column_name"], coltype=r["coltype"], nullable=r["nullable"],
                    col_description=r["col_description"],
                    col_nominal_type=r["nominal_type"] or r["coltype"],
                    col_max_len=r["col_max_len"],
                    col_default=r["col_default"],
                )
            )
    for qi, tbl in tables.items():
        tbl.pk_cols = pk_map.get((qi.schema, qi.name), [])

    # --- routines (functions) for /rpc/ — port of ``baseFuncSqlQuery`` (slice) --
    rrows = await pool.fetch(
        """
        SELECT p.oid AS oid, n.nspname AS sch, p.proname AS name, p.proretset AS returns_setof,
               pg_catalog.format_type(p.prorettype, NULL) AS ret_type,
               t.typtype AS typtype, p.provariadic > 0 AS has_variadic,
               coalesce(fs.kvs, '{}'::record[]) AS func_settings
        FROM pg_proc p
        JOIN pg_namespace n ON n.oid = p.pronamespace
        JOIN pg_type t ON t.oid = p.prorettype
        LEFT JOIN LATERAL (
          SELECT array_agg(row(
            substr(setting, 1, strpos(setting, '=') - 1),
            substr(setting, strpos(setting, '=') + 1)
          )) AS kvs
          FROM unnest(p.proconfig) AS setting
          WHERE setting ~ ANY($2::text[])
        ) fs ON TRUE
        WHERE n.nspname = ANY($1::text[]) AND p.prokind = 'f'
          AND has_function_privilege(p.oid, 'EXECUTE')
        """,
        schemas,
        list(conf.db_hoisted_tx_settings or []),
    )
    prows = await pool.fetch(
        """
        SELECT p.oid AS oid, n.nspname AS sch, p.proname AS name,
               COALESCE(p.proargnames[t.ord], '') AS argname,
               pg_catalog.format_type(t.argtype, NULL) AS argtype, t.ord
        FROM pg_proc p
        JOIN pg_namespace n ON n.oid = p.pronamespace
        JOIN LATERAL unnest(p.proargtypes::oid[])
          WITH ORDINALITY AS t(argtype, ord) ON true
        WHERE n.nspname = ANY($1::text[]) AND p.prokind = 'f'
        ORDER BY n.nspname, p.proname, t.ord
        """,
        schemas,
    )
    # ``proargtypes`` holds only IN params (port of ``pdParams``); names come
    # from ``proargnames`` by index ('' for all-unnamed functions where
    # proargnames is NULL — proargnames[i] is NULL-safe via COALESCE).
    # Group params by function oid — routines can be overloaded (same name,
    # different signature), so params must be grouped per-overload, not per-name.
    params_by_oid: dict[int, list[RoutineParam]] = {}
    for r in prows:
        params_by_oid.setdefault(r["oid"], []).append(
            RoutineParam(name=r["argname"], param_type=r["argtype"])
        )
    routines: dict[QualifiedIdentifier, list[Routine]] = {}
    for r in rrows:
        qi = QualifiedIdentifier(schema=r["sch"], name=r["name"])
        # ``pg_type.typtype`` is a PG ``"char"`` which asyncpg returns as bytes.
        typtype = r["typtype"]
        if isinstance(typtype, (bytes, bytearray)):
            typtype = typtype.decode()
        # ``func_settings`` is an array of (name, value) records; asyncpg returns
        # it as a list of tuples. Empty when no hoisted settings match.
        func_settings = [(kv[0], kv[1]) for kv in (r["func_settings"] or [])]
        routines.setdefault(qi, []).append(
            Routine(
                qi=qi,
                params=params_by_oid.get(r["oid"], []),
                returns_setof=r["returns_setof"],
                ret_kind=_ret_kind(r["ret_type"], typtype),
                ret_type=r["ret_type"],
                has_variadic=r["has_variadic"],
                func_settings=func_settings,
            )
        )

    # --- FK relationships for resource embedding (port of ``allRelations``) ---
    fk_rows = await pool.fetch(
        """
        WITH pks_uniques_cols AS (
          SELECT oid, conrelid, array_agg(key ORDER BY key) AS cols
          FROM pg_constraint, unnest(conkey) WITH ORDINALITY AS _(key, ord)
          WHERE contype IN ('p', 'u') AND conparentid = 0
          GROUP BY oid, conrelid
        )
        SELECT ns1.nspname AS table_schema, tab.relname AS table_name,
               ns2.nspname AS foreign_schema, other.relname AS foreign_name,
               traint.conrelid = traint.confrelid AS is_self,
               traint.conname AS constraint_name,
               array_agg(cols.attname ORDER BY ord) AS cols,
               array_agg(refs.attname ORDER BY ord) AS fcols,
               (array_agg(cols.attnum ORDER BY cols.attnum) IN
                  (SELECT cols FROM pks_uniques_cols WHERE conrelid = traint.conrelid)) AS is_one_to_one
        FROM pg_constraint traint
        JOIN LATERAL unnest(traint.conkey, traint.confkey)
          WITH ORDINALITY AS _(col, ref, ord) ON true
        JOIN pg_attribute cols ON cols.attrelid = traint.conrelid AND cols.attnum = col
        JOIN pg_attribute refs ON refs.attrelid = traint.confrelid AND refs.attnum = ref
        JOIN pg_namespace ns1 ON ns1.oid = traint.connamespace
        JOIN pg_class tab ON tab.oid = traint.conrelid
        JOIN pg_class other ON other.oid = traint.confrelid
        JOIN pg_namespace ns2 ON ns2.oid = other.relnamespace
        WHERE traint.contype = 'f' AND traint.conparentid = 0
          AND ns1.nspname = ANY($1::text[])
        GROUP BY ns1.nspname, tab.relname, ns2.nspname, other.relname,
                 traint.conrelid, traint.confrelid, traint.conname
        """,
        schemas,
    )
    by_source: dict[QualifiedIdentifier, list[Relationship]] = {}
    by_target: dict[QualifiedIdentifier, list[Relationship]] = {}
    for r in fk_rows:
        owner = QualifiedIdentifier(schema=r["table_schema"], name=r["table_name"])
        target = QualifiedIdentifier(schema=r["foreign_schema"], name=r["foreign_name"])
        rel = Relationship(
            rel_table=owner, rel_foreign_table=target,
            rel_is_self=r["is_self"],
            rel_columns=list(zip(r["cols"], r["fcols"])),
            constraint_name=r["constraint_name"],
            cardinality=(Cardinality.O2O if r["is_one_to_one"] else Cardinality.M2O),
        )
        by_source.setdefault(owner, []).append(rel)
        by_target.setdefault(target, []).append(rel)

    # addM2MRels: detect many-to-many relationships through junction tables
    # (port of ``SchemaCache.addM2MRels``). A junction ``jt`` owns two FKs
    # (cons1→source, cons2→target); if the junction columns of both FKs are a
    # subset of the junction's PK, it's a M2M ``source -> target``.
    all_m2o: list[Relationship] = [r for rs in by_source.values() for r in rs]
    indexed: dict[QualifiedIdentifier, list[Relationship]] = {}
    for rel in all_m2o:
        indexed.setdefault(rel.rel_table, []).append(rel)  # rel_table = junction (FK owner)
    for jt, j_rels in indexed.items():
        jt_tbl = tables.get(jt)
        pk = set(jt_tbl.pk_cols) if jt_tbl else set()
        if not pk:
            continue
        for cons1 in j_rels:  # junction -> source (t)
            t = cons1.rel_foreign_table
            cols1 = cons1.rel_columns  # [(junction_col, source_col)]
            for cons2 in j_rels:  # junction -> target (ft)
                if cons1.constraint_name == cons2.constraint_name:
                    continue
                ft = cons2.rel_foreign_table
                cols2 = cons2.rel_columns  # [(junction_col, target_col)]
                jt_cols = {c for c, _ in cols1} | {c for c, _ in cols2}
                if jt_cols <= pk:
                    jun = Junction(
                        table=jt,
                        cons_source=cons1.constraint_name,
                        cons_target=cons2.constraint_name,
                        cols_source=[(sc, jc) for jc, sc in cols1],  # swap → [(source_col, junction_col)]
                        fcols=[(tc, jc) for jc, tc in cols2],  # swap → [(target_col, junction_col)]
                    )
                    m2m = Relationship(
                        rel_table=t, rel_foreign_table=ft,
                        rel_is_self=(t == ft), cardinality=Cardinality.M2M,
                        constraint_name=jt.name, junction=jun,
                    )
                    by_source.setdefault(t, []).append(m2m)

    # Timezones (port of ``timezones`` — ``pg_timezone_names``).
    tz_rows = await pool.fetch("SELECT name FROM pg_timezone_names ORDER BY name")
    timezones = [r["name"] for r in tz_rows]

    return SchemaCache(tables=tables, routines=routines,
                       relationships_by_source=by_source,
                       relationships_by_target=by_target, timezones=timezones)


def get_table(scache: SchemaCache, schema: Schema, name: str) -> Table | None:
    """Look up a table by schema + name — used by ``Plan.action_plan``."""
    return scache.tables.get(QualifiedIdentifier(schema=schema, name=name))


def get_routines(scache: SchemaCache, schema: Schema, name: str) -> list[Routine]:
    """Look up (possibly overloaded) routines by schema + name."""
    return scache.routines.get(QualifiedIdentifier(schema=schema, name=name), [])


__all__ = [
    "Cardinality",
    "Column",
    "Relationship",
    "RetKind",
    "Routine",
    "RoutineParam",
    "SchemaCache",
    "Table",
    "get_routines",
    "get_table",
    "query_schema_cache",
]