"""Plan — port of ``src/PostgREST/Plan.hs``.

``action_plan`` takes the parsed ``ApiRequest`` + ``SchemaCache`` and produces
either a ``WrappedReadPlan`` (GET/HEAD) or a ``MutateReadPlan`` (POST/PATCH/
PUT/DELETE). The Query stage turns the chosen plan into SQL.

Phase 2/6 slice: reads carry select/where/order/range; mutations carry the
``MutatePlan`` (Insert/Update/Delete) built from the payload + filters +
``on_conflict``/``Prefer: resolution``. Embeds (``SelectRelation``/spread) and
relation order are deferred to Phase 4 (relationships).
"""

from __future__ import annotations

from ..apirequest.types import (
    ActionKind,
    ApiRequest,
    JoinType,
    Mutation,
    SelectField,
    SelectRelation,
    SpreadRelation,
    Stmnt,
)
from ..config import AppConfig
from ..error import ApiRequestError, NoRelBetween, NotEmbedded, NoRpc, SchemaCacheError
from ..media_type import MT_APPLICATION_JSON
from ..plan.call_plan import CallReadPlan
from ..plan.mutate_plan import Delete, Insert, MutateReadPlan, Update
from ..plan.read_plan import Embed, WrappedReadPlan
from ..schemacache import Relationship, SchemaCache, get_routines, get_table
from ..schemacache.relationship import Cardinality
from ..apirequest.types import Field  # noqa: E402


def _resolve_table(api_req: ApiRequest, scache: SchemaCache):
    assert api_req.action.qi is not None
    table = get_table(scache, api_req.action.qi.schema, api_req.action.qi.name)
    if table is None:
        raise SchemaCacheError(
            f'Could not find the table \'{api_req.action.qi.schema}.{api_req.action.qi.name}\' in the schema cache'
        )
    return table


def _embed_candidates(parent_qi, scache):
    """Yield (rel, foreign_table, origin_cols, foreign_cols, is_fview, to_one)
    for every relationship reachable from ``parent_qi`` — port of ``findRel``'s
    ``rels`` (M2O from by_source, O2M from by_target, M2M from by_source).
    ``origin_cols``/``foreign_cols`` are the FK cols on the parent/other side.
    """
    for rel in scache.relationships_by_source.get(parent_qi, []):
        if rel.cardinality is Cardinality.M2M:
            yield rel, rel.rel_foreign_table, [], [], False, False
        else:  # M2O: parent owns the FK → to-one; foreign = referenced table
            yield (rel, rel.rel_foreign_table,
                   [c for c, _ in rel.rel_columns], [fc for _, fc in rel.rel_columns],
                   False, True)
    for rel in scache.relationships_by_target.get(parent_qi, []):
        if rel.cardinality is Cardinality.M2M:
            continue
        # O2M: parent is the referenced table → to-many; foreign = owner table.
        yield (rel, rel.rel_table,
               [fc for _, fc in rel.rel_columns], [c for c, _ in rel.rel_columns],
               False, False)


def _find_relationship(parent_qi, relation_name, scache, hint=None) -> Relationship | None:
    """Port of ``Plan.findRel`` — match an embed name to a relationship from
    ``parent_qi`` (optionally disambiguated by ``hint``). Raises
    ``AmbiguousRelBetween`` (PGRST201, 300) when more than one relationship
    matches; returns None when none match.
    """
    matched: list = []
    for rel, ftbl, ocols, fcols, is_fview, _to_one in _embed_candidates(parent_qi, scache):
        cons = rel.constraint_name
        is_m2m = rel.cardinality is Cardinality.M2M
        jun_name = rel.junction.table.name if (is_m2m and rel.junction) else ""
        if hint:
            if ftbl.name != relation_name:
                continue
            if (cons == hint or any(c == hint for c in ocols)
                    or any(c == hint for c in fcols) or jun_name == hint):
                matched.append(rel)
        else:
            if ftbl.name == relation_name:
                matched.append(rel)
            elif (not is_fview) and (cons == relation_name or any(c == relation_name for c in ocols)):
                matched.append(rel)
    if len(matched) > 1:
        from ..error import AmbiguousRelBetween
        raise AmbiguousRelBetween(parent_qi.name, relation_name, matched)
    return matched[0] if matched else None


def _resolve_select(forest, parent_qi, parent_table, scache, conf, depth=1, parent_alias=None):
    """Return (top_select_fields, embeds) for a select forest (recursive)."""
    select: list[SelectField] = []
    embeds: list[Embed] = []
    palias = parent_alias or parent_qi.name
    for item, children in forest:
        if isinstance(item, SelectField):
            select.append(item)
        elif isinstance(item, SpreadRelation):
            embeds.append(_resolve_embed(item, children, parent_qi, scache, conf, spread=True, depth=depth, parent_alias=palias))
        elif isinstance(item, SelectRelation):
            embeds.append(_resolve_embed(item, children, parent_qi, scache, conf, spread=False, depth=depth, parent_alias=palias))
    if not select and not embeds:
        select = [SelectField(fld=Field(name="*"))]
    return select, embeds


def _suggest_embed_target(parent_qi, relation_name, scache) -> tuple[str, str] | None:
    """Port of ``noRelBetweenHint`` (approximate, via difflib) — returns
    ``(suggestion, instead_of)``. If the parent has relationships, suggest a
    close foreign-table name for the child; else suggest a close table name for
    the parent."""
    import difflib
    children = sorted({ft.name for _, ft, *_ in _embed_candidates(parent_qi, scache)})
    if children:
        close = difflib.get_close_matches(relation_name, children, n=1, cutoff=0.6)
        return (close[0], relation_name) if close else None
    # Parent has no relationships: suggest a close table name for the parent.
    parents = sorted(t.qi.name for t in scache.tables.values() if t.qi.name != parent_qi.name)
    close = difflib.get_close_matches(parent_qi.name, parents, n=1, cutoff=0.5)
    return (close[0], parent_qi.name) if close else None


def _resolve_embed(sel_rel, children_forest, parent_qi, scache, conf, spread=False, depth=1, parent_alias=None) -> Embed:
    """Resolve a ``SelectRelation``/``SpreadRelation`` to an ``Embed``."""
    relation_name = sel_rel.relation
    hint = getattr(sel_rel, 'hint', None)
    rel = _find_relationship(parent_qi, relation_name, scache, hint=hint)
    if rel is None:
        # Port of ``NoRelBetween``: details includes "using the hint '<h>'" when
        # a hint was given; the hint field suggests a close foreign-table name.
        hint_clause = f" using the hint '{hint}'" if hint else ""
        details = (f"Searched for a foreign key relationship between '{parent_qi.name}' "
                   f"and '{relation_name}'{hint_clause} in the schema '{parent_qi.schema}', "
                   f"but no matches were found.")
        suggest = _suggest_embed_target(parent_qi, relation_name, scache)
        pgrst_hint = (f"Perhaps you meant '{suggest[0]}' instead of '{suggest[1]}'." if suggest else None)
        raise NoRelBetween(
            f"Could not find a relationship between '{parent_qi.name}' and '{relation_name}' in the schema cache",
            details=details, pgrst_hint=pgrst_hint,
        )
    spread_fields: list[tuple[str, str | None]] = []
    if spread:
        # The spread's selected fields come from the children forest (only the
        # top-level SelectFields; nested embeds inside a spread are deferred).
        for item, _kids in children_forest:
            if isinstance(item, SelectField):
                spread_fields.append((item.fld.name, item.alias))
        if not spread_fields:
            spread_fields = [("*", None)]
    if rel.cardinality is Cardinality.M2M:
        # M2M: parent=source (rel_table), child=target (rel_foreign_table),
        # to-many via the junction. The child FROM lists the junction (implicit
        # join) + the child WHERE carries junction→child + junction→parent.
        jun = rel.junction
        assert jun is not None
        child_qi = rel.rel_foreign_table
        child_table = get_table(scache, child_qi.schema, child_qi.name)
        if child_table is None:
            raise SchemaCacheError(
                f"Could not find the table '{child_qi.schema}.{child_qi.name}' in the schema cache"
            )
        _fa = f"{child_qi.name}_{depth}"
        child_select, child_embeds = _resolve_select(children_forest, child_qi, child_table, scache, conf, depth=depth+1, parent_alias=_fa)
        child = WrappedReadPlan(
            qi=child_qi, table=child_table, alias=_fa,
            select=child_select, where_=[], order=[], range_=None,
            media=MT_APPLICATION_JSON, headers_only=False, embeds=child_embeds,
        )
        agg_alias = f"{rel.rel_table.name}_{relation_name}_{depth}"
        return Embed(
            name=getattr(sel_rel, "alias", None) or relation_name,
            agg_alias=agg_alias, from_alias=f"{child_qi.name}_{depth}", to_one=False,
            join_cols=[], inner=sel_rel.join_type is JoinType.INNER, child=child,
            rel_name=relation_name, rel_alias=getattr(sel_rel, "alias", None),
            junction_qi=jun.table,
            # junction→child: junction.<jc> = child.<cc>  (fcols = [(target_col, junction_col)])
            junction_child_cols=[(jc, cc) for cc, jc in jun.fcols],
            # junction→parent: junction.<jp> = parent.<pc>  (cols_source = [(source_col, junction_col)])
            junction_parent_cols=[(jc, pc) for pc, jc in jun.cols_source],
            spread=spread, spread_fields=spread_fields,
        )
    if parent_qi == rel.rel_table:
        # parent owns the FK → M2O (to-one); child = referenced table.
        to_one = True
        child_qi = rel.rel_foreign_table
        join_cols = [(fcol, ocol) for (ocol, fcol) in rel.rel_columns]
    else:  # parent == rel.rel_foreign_table → reverse direction.
        child_qi = rel.rel_table
        join_cols = [(ocol, fcol) for (ocol, fcol) in rel.rel_columns]
        # O2O is to-one in both directions; O2M (the plain reverse) is to-many.
        to_one = rel.cardinality is Cardinality.O2O
    child_table = get_table(scache, child_qi.schema, child_qi.name)
    if child_table is None:
        raise SchemaCacheError(
            f"Could not find the table '{child_qi.schema}.{child_qi.name}' in the schema cache"
        )
    _fa = f"{child_qi.name}_{depth}"
    child_select, child_embeds = _resolve_select(children_forest, child_qi, child_table, scache, conf, depth=depth+1, parent_alias=_fa)
    child = WrappedReadPlan(
        qi=child_qi, table=child_table, alias=_fa,
        select=child_select, where_=[], order=[], range_=None,
        media=MT_APPLICATION_JSON, headers_only=False, embeds=child_embeds,
    )
    agg_alias = f"{rel.rel_table.name}_{relation_name}_{depth}"
    return Embed(
        name=getattr(sel_rel, "alias", None) or relation_name,
        agg_alias=agg_alias, from_alias=f"{child_qi.name}_{depth}", to_one=to_one, join_cols=join_cols,
        inner=sel_rel.join_type is JoinType.INNER, child=child,
        rel_name=relation_name, rel_alias=getattr(sel_rel, "alias", None),
        spread=spread, spread_fields=spread_fields,
    )


def _build_read_plan(api_req: ApiRequest, conf: AppConfig, table, scache) -> WrappedReadPlan:
    qp = api_req.query_params
    parent_qi = api_req.action.qi
    assert parent_qi is not None
    select, embeds = _resolve_select(qp.select, parent_qi, table, scache, conf)
    if not conf.db_aggregates_enabled and any(s.agg_function is not None for s in select):
        from ..error import AggregatesNotAllowed

        raise AggregatesNotAllowed("Use of aggregate functions is not allowed")
    where_ = [Stmnt(flt=f) for f in qp.filters_root] + [
        t for path, t in qp.logic if not path
    ]
    order: list = [t for path, terms in qp.order if not path for t in terms]
    # Apply embed-prefixed orders/filters/logic to the embed tree (port of
    # ``Plan.addOrders``/``addLogicTrees`` + ``updateNode``). Matches each path
    # element to an embed by alias (or relation name when
    # ``url-use-legacy-target-names`` is on), sets ``legacy_match`` when matched
    # by relation name + an alias, and raises ``NotEmbedded`` (PGRST108) when no
    # match is found.
    legacy = conf.url_use_legacy_target_names
    legacy_warns: list[tuple[str, str]] = []

    def _find(embeds, target, allow_legacy):
        for emb in embeds:
            if allow_legacy and (emb.rel_name == target or emb.rel_alias == target):
                return emb
            if not allow_legacy and (emb.rel_alias or emb.rel_name) == target:
                return emb
        return None

    def _apply(embeds, path, apply_fn):
        target, *rest = path
        emb = _find(embeds, target, legacy)
        if emb is None:
            hint_pair = None
            if not legacy:
                leg = _find(embeds, target, True)
                if leg is not None and leg.rel_alias and leg.rel_alias != target:
                    hint_pair = (leg.rel_name, leg.rel_alias)
            raise NotEmbedded(target, hint_pair)
        if emb.rel_name == target and emb.rel_alias and emb.rel_alias != target:
            emb.legacy_match = True
            if (emb.rel_name, emb.rel_alias) not in legacy_warns:
                legacy_warns.append((emb.rel_name, emb.rel_alias))
        if rest:
            _apply(emb.child.embeds, rest, apply_fn)
        else:
            apply_fn(emb.child)

    for path, terms in qp.order:
        if path:
            _apply(embeds, path, lambda child, ts=terms: child.order.extend(ts))
    for path, flt in qp.filters_not_root:
        _apply(embeds, path, lambda child, f=flt: child.where_.append(Stmnt(flt=f)))
    for path, tree in qp.logic:
        if path:
            _apply(embeds, path, lambda child, t=tree: child.where_.append(t))
    # db-max-rows caps the response range (port of ``treeRestrictRange`` /
    # ``restrictRange``). Applied to the root range before building the query.
    from ..range_query import restrict_range as _restrict_range
    root_range = _restrict_range(conf.db_max_rows, api_req.range_) if conf.db_max_rows else api_req.range_
    return WrappedReadPlan(
        qi=parent_qi, table=table, alias=parent_qi.name,
        select=select, where_=where_, order=order,
        range_=root_range, media=api_req.accepted_media or MT_APPLICATION_JSON,
        headers_only=api_req.is_head, embeds=embeds,
        legacy_warnings=legacy_warns,
    )


def _build_mutate_plan(api_req: ApiRequest, conf: AppConfig, table):
    """Build a ``MutateReadPlan`` for POST/PATCH/PUT/DELETE."""
    qp = api_req.query_params
    mutation = api_req.action.mutation
    assert mutation is not None
    qi = api_req.action.qi
    assert qi is not None

    where_ = [Stmnt(flt=f) for f in qp.filters_root] + [t for path, t in qp.logic if not path]
    returning = [c.name for c in table.columns]  # RETURNING all columns (slice)
    prefs = api_req.preferences

    # on_conflict: from ?on_conflict= (+ Prefer: resolution) or PUT upsert on PK.
    resolution = getattr(prefs, "resolution", None) if prefs else None
    on_conflict = None
    if qp.on_conflict:
        on_conflict = (resolution or "merge-duplicates", qp.on_conflict)
    elif mutation is Mutation.SINGLE_UPSERT and table.pk_cols:
        on_conflict = ("merge-duplicates", list(table.pk_cols))
    elif resolution == "merge-duplicates" and table.pk_cols:
        on_conflict = ("merge-duplicates", list(table.pk_cols))

    if mutation is Mutation.DELETE:
        mutate = Delete(qi=qi, where_=where_, returning=returning)
    else:
        payload = api_req.payload
        if payload is None:
            raise ApiRequestError("Empty or invalid json")
        # Map payload keys to cached columns (with types for json_to_recordset).
        cols = []
        for key in sorted(payload.pay_keys):
            col = table.column(key)
            if col is None:
                raise ApiRequestError(
                    f'Column "{key}" does not exist in "{qi.name}"'
                )
            cols.append(col)
        if mutation is Mutation.UPDATE:
            mutate = Update(qi=qi, cols=cols, body=payload.raw, where_=where_,
                            returning=returning)
        else:  # CREATE or SINGLE_UPSERT
            mutate = Insert(qi=qi, cols=cols, body=payload.raw, on_conflict=on_conflict,
                            where_=where_, returning=returning, pk_cols=list(table.pk_cols))

    return MutateReadPlan(
        mutate=mutate, qi=qi, table=table, select=[],
        media=MT_APPLICATION_JSON, headers_only=api_req.is_head,
    )


def _build_call_plan(api_req: ApiRequest, conf: AppConfig, scache: SchemaCache) -> CallReadPlan:
    """Build a ``CallReadPlan`` for GET/POST ``/rpc/<name>`` (slice)."""
    import json as _json

    assert api_req.action.qi is not None
    qi = api_req.action.qi
    is_get = (
        api_req.action.invoke_method is not None
        and api_req.action.invoke_method.name == "INV_READ"
    )

    # Resolve named args (text). GET → query params; POST → JSON body object.
    if is_get:
        args: dict[str, str | None] = dict(api_req.query_params.params)
    else:
        if api_req.payload is not None and api_req.payload.urlencoded_params is not None:
            # Form-urlencoded RPC POST (port of ``ProcessedUrlEncoded``): args
            # are the form fields (text values).
            parsed = api_req.payload.urlencoded_params
        else:
            raw = api_req.payload.raw if api_req.payload is not None else b""
            try:
                parsed = _json.loads(raw) if raw else {}
            except (ValueError, _json.JSONDecodeError):
                raise ApiRequestError("Empty or invalid json")
            if not isinstance(parsed, dict):
                raise ApiRequestError("Empty or invalid json")

        def _to_text(v):  # noqa: ANN001  — PostgREST passes args as text (HE.unknown)
            if v is None:
                return None
            if isinstance(v, bool):
                return "true" if v else "false"
            if isinstance(v, str):
                return v
            if isinstance(v, (int, float)):
                return str(v)
            return _json.dumps(v)

        args = {k: _to_text(v) for k, v in parsed.items() if v is not None}

    # Routine lookup by argument names (port of NoRpc/overload resolution):
    # pick the routine whose params are a superset of the provided args (prefer
    # an exact name match). No match → NoRpc (PGRST202).
    routines = get_routines(scache, qi.schema, qi.name)
    provided = set(args.keys())

    def _matches_params(r):
        # Port of ``Plan.findProc`` ``matchesParams`` — required vs optional.
        params = r.params
        req = {p.name for p in params if p.required}
        opt = {p.name for p in params if not p.required}
        if not params:
            return not provided
        if opt and not req:
            return provided <= opt          # optional-only: provided ⊆ optional
        if req and not opt:
            return provided == req          # required-only: exact match
        return (provided - opt) == req      # mixed: provided ⊇ required + ⊆ all

    matched = [r for r in routines if _matches_params(r)]
    if len(matched) > 1:
        from ..error import AmbiguousRpc
        raise AmbiguousRpc(matched)
    if not matched:
        if is_get:
            param_desc = " without parameters" if not provided else f"({', '.join(sorted(provided))})"
            message = f"Could not find the function {qi.schema}.{qi.name}{param_desc} in the schema cache"
            if provided:
                keys = ', '.join(sorted(provided))
                plural = "s" if len(provided) > 1 else ""
                details = (f"Searched for the function {qi.schema}.{qi.name} with parameter{plural} {keys}, "
                           f"but no matches were found in the schema cache.")
            else:
                details = (f"Searched for the function {qi.schema}.{qi.name} without parameters, "
                           f"but no matches were found in the schema cache.")
        else:
            keys = ', '.join(sorted(provided))
            message = f"Could not find the function {qi.schema}.{qi.name}({keys}) in the schema cache"
            details = (f"Searched for the function {qi.schema}.{qi.name} with parameter {keys} "
                       f"or with a single unnamed json/jsonb parameter, but no matches were found in the schema cache.")
        raise NoRpc(message, details=details)
    routine = matched[0]

    return CallReadPlan(
        routine=routine, qi=qi, args=args, range_=api_req.range_,
        media=MT_APPLICATION_JSON, headers_only=api_req.is_head, is_get=is_get,
    )


def action_plan(api_req: ApiRequest, conf: AppConfig, scache: SchemaCache):
    """Port of ``Plan.actionPlan`` — returns a ``WrappedReadPlan``,
    ``MutateReadPlan`` or ``CallReadPlan``.
    """
    action = api_req.action
    if action.kind is ActionKind.RELATION_READ:
        return _build_read_plan(api_req, conf, _resolve_table(api_req, scache), scache)
    if action.kind is ActionKind.RELATION_MUTATE:
        return _build_mutate_plan(api_req, conf, _resolve_table(api_req, scache))
    if action.kind is ActionKind.ROUTINE:
        return _build_call_plan(api_req, conf, scache)
    raise SchemaCacheError(
        f"action {action.kind.value!r} not implemented in slice (Phase 4/6)"
    )


__all__ = ["action_plan"]