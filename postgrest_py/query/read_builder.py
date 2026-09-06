"""Read query builder — port of ``Query/QueryBuilder.readPlanToQuery``.

Recursively builds the read SQL for a ``WrappedReadPlan`` (which may carry a
forest of embedded relations). Each embed becomes a ``LEFT/INNER JOIN LATERAL``
of the child's read query:

  - to-one (M2O): ``LEFT JOIN LATERAL ( child ) AS <a> ON TRUE``; the select
    emits ``row_to_json(<a>.*)::jsonb AS <name>`` (``null`` when no row matches,
    via the LEFT JOIN).
  - to-many (O2M / M2M): ``LEFT JOIN LATERAL ( SELECT json_agg(<a>)::jsonb AS
    <a> FROM ( child ) AS <a> ) AS <a> ON TRUE``; the select emits
    ``COALESCE(<a>.<a>, '[]') AS <name>``. For M2M the child ``FROM`` also lists
    the junction table (implicit join) and the child ``WHERE`` carries the
    junction→child + junction→parent conditions (port of ``fromF``/``getJoin
    Conditions`` M2M branches).
  - spread (``...rel(...)``): the relation's columns are flattened into the
    parent row instead of nesting under ``name``. To-one spread →
    ``<a>."<f>" AS "<f>"``; to-many spread → one ``COALESCE(json_agg(<a>.<f>
    ORDER BY …),'[]')::jsonb AS "<f>"`` array per spread field (port of
    ``pgFmtSpreadSelectItem``/``pgFmtSpreadJoinSelectItem``).

The child's WHERE carries the FK join condition (``<child>.col = <parent>.col``)
referencing the parent alias (LATERAL). Returns ``(sql, where_clause)`` so the
caller can reuse the where clause for the ``count=exact`` count CTE.
"""

from __future__ import annotations

from ..plan.read_plan import Embed, WrappedReadPlan
from ..schemacache.identifiers import escape_ident, from_qualified
from .sql_fragment import (
    limit_offset_f,
    pg_fmt_logic_tree,
    pg_fmt_order_term,
    pg_fmt_select_item,
)


def _fk_condition(emb: Embed, parent_alias: str) -> str:
    """``child.child_col = parent.parent_col`` for each FK column pair."""
    pa = escape_ident(parent_alias)
    ea = escape_ident(emb.from_alias)
    return " AND ".join(
        f"{ea}.{escape_ident(cc)} = {pa}.{escape_ident(pc)}"
        for cc, pc in emb.join_cols
    )


def _embed_select(emb: Embed) -> str:
    """The parent's SELECT item for an embed (port of ``getJoinSelects``)."""
    ealias = escape_ident(emb.agg_alias)
    if emb.spread:
        # Spread: flatten the relation's columns into the parent row.
        return _spread_select_items(emb)
    out = escape_ident(emb.name)
    if emb.to_one:
        return f"row_to_json({ealias}.*)::jsonb AS {out}"
    return f"COALESCE({ealias}.{ealias}, '[]') AS {out}"


def _spread_select_items(emb: Embed) -> str:
    """Parent SELECT items for a spread embed (port of ``pgFmtSpreadSelectItem``)."""
    ealias = escape_ident(emb.agg_alias)
    parts: list[str] = []
    for field, alias in emb.spread_fields:
        col = escape_ident(field) if field != "*" else "*"
        out = escape_ident(alias or field) if field != "*" else escape_ident(emb.agg_alias)
        if emb.to_one:
            parts.append(f"{ealias}.{col} AS {out}")
        else:
            # To-many spread: aggregate each spread field into a JSON array
            # (port of ``pgFmtSpreadJoinSelectItem`` — ``COALESCE(json_agg(...),
            # '[]')::jsonb AS <field>``; the array is produced inside the LATERAL
            # join and surfaced here as ``<a>.<field>``).
            parts.append(f"{ealias}.{escape_ident(alias or field)} AS {out}")
    return ", ".join(parts)


def _embed_join(emb: Embed, parent_alias: str, params: list) -> str:
    """The ``JOIN LATERAL`` for an embed (port of ``getJoin``)."""
    ealias = escape_ident(emb.agg_alias)
    join_type = "INNER" if emb.inner else "LEFT"
    cond = f"{ealias} IS NOT NULL" if emb.inner else "TRUE"

    # M2M: the child FROM lists the junction (implicit join); the child WHERE
    # carries junction→child + junction→parent (the latter references the
    # parent alias via LATERAL).
    if emb.is_m2m:
        child_sql, _ = read_plan_to_query(
            emb.child, params, fk_where=_m2m_where(emb, parent_alias),
            extra_from=emb.junction_qi,
        )
    else:
        child_sql, _ = read_plan_to_query(
            emb.child, params, fk_where=_fk_condition(emb, parent_alias),
        )

    if emb.to_one and not emb.spread:
        return f"{join_type} JOIN LATERAL ( {child_sql} ) AS {ealias} ON TRUE"
    if emb.to_one and emb.spread:
        # To-one spread: plain LATERAL (subquery SELECTs the spread fields).
        return f"{join_type} JOIN LATERAL ( {child_sql} ) AS {ealias} ON TRUE"
    if emb.spread and not emb.to_one:
        # To-many spread: build the per-field json_agg arrays inside the join.
        agg_selects = ", ".join(
            f"COALESCE(json_agg({ealias}.{escape_ident(f)}), '[]')::jsonb AS {escape_ident(a or f)}"
            for f, a in emb.spread_fields if f != "*"
        )
        spread_star = any(f == "*" for f, _ in emb.spread_fields)
        head = f"SELECT json_agg({ealias})::jsonb AS {ealias}"
        if spread_star:
            inner = f"{head} FROM ( {child_sql} ) AS {ealias}"
            return f"{join_type} JOIN LATERAL ( {inner} ) AS {ealias} ON {cond}"
        inner = f"{head}, {agg_selects} FROM ( {child_sql} ) AS {ealias}"
        return f"{join_type} JOIN LATERAL ( {inner} ) AS {ealias} ON {cond}"
    # to-many (O2M / M2M) json_agg.
    inner = f"SELECT json_agg({ealias})::jsonb AS {ealias} FROM ( {child_sql} ) AS {ealias}"
    return f"{join_type} JOIN LATERAL ( {inner} ) AS {ealias} ON {cond}"


def _m2m_where(emb: Embed, parent_alias: str) -> str:
    """M2M join conditions: junction→child + junction→parent (LATERAL)."""
    pa = escape_ident(parent_alias)
    ea = escape_ident(emb.from_alias)
    assert emb.junction_qi is not None
    jn = from_qualified(emb.junction_qi)  # junction referenced by real name
    parts: list[str] = []
    # junction.<jc> = child.<cc>
    for jc, cc in emb.junction_child_cols:
        parts.append(f"{jn}.{escape_ident(jc)} = {ea}.{escape_ident(cc)}")
    # junction.<jp> = parent.<pc>  (LATERAL — references parent alias)
    for jp, pc in emb.junction_parent_cols:
        parts.append(f"{jn}.{escape_ident(jp)} = {pa}.{escape_ident(pc)}")
    return " AND ".join(parts)


def read_plan_to_query(
    node: WrappedReadPlan,
    params: list,
    fk_where: str = "",
    extra_from: "QualifiedIdentifier | None" = None,
) -> tuple[str, str]:
    """Port of ``QueryBuilder.readPlanToQuery`` (slice: flat + FK/M2M embeds)."""
    table_ref = escape_ident(node.alias)

    select_parts = [
        pg_fmt_select_item(table_ref, sel, node.table, params) for sel in node.select
    ] + [_embed_select(emb) for emb in node.embeds]
    items = ", ".join(select_parts) if select_parts else "*"

    from_clause = f"FROM {from_qualified(node.qi)} AS {table_ref}"
    if extra_from is not None:
        # M2M: junction table joins implicitly (comma-separated, unaliased).
        from_clause += f", {from_qualified(extra_from)}"

    joins = "".join(" " + _embed_join(emb, node.alias, params) for emb in node.embeds)

    where_parts = [pg_fmt_logic_tree(table_ref, t, node.table, params) for t in node.where_]
    if fk_where:
        where_parts.append(fk_where)
    where_clause = " WHERE " + " AND ".join(where_parts) if where_parts else ""

    order = (
        " ORDER BY " + ", ".join(pg_fmt_order_term(table_ref, t, node.table, params) for t in node.order)
        if node.order
        else ""
    )
    limit_offset = limit_offset_f(node.range_, params)

    sql = f"SELECT {items} {from_clause}{joins}{where_clause}{order}{limit_offset}"
    return sql, where_clause


__all__ = ["read_plan_to_query"]