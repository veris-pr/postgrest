"""App — port of ``src/PostgREST/App.hs``.

Composes the request pipeline behind a single catch-all route. PostgREST is a
dynamic, schema-driven API (paths come from the database, not from code), so
there are no static routes — one ``/{path:path}`` handler runs:

  Auth.getAuthResult        → AuthResult (role, claims)
  ApiRequest.userApiRequest → ApiRequest  (parsed path/method/range/body)
  Plan.actionPlan           → WrappedReadPlan (resolved against SchemaCache)
  Query.mainQuery           → MainQuery   (SQL + params)
  MainTx.mainTx             → ResultSet   (executed via asyncpg pool)
  Response.actionResponse   → PgrstResponse (status, headers, body bytes)

``run`` mirrors ``App.run``: bootstrap the pool + schema cache (Haskell's
``AppState.init`` + ``schemaCacheLoader`` + ``waitForSchemaCacheInit``), then
serve the main + admin sockets concurrently and drain on shutdown.

See PORTING_PLAN.md §3.4 for the FastAPI fit/gotchas (auto-OpenAPI disabled,
error handlers overridden).
"""

from __future__ import annotations

import asyncio
import signal
import sys

import asyncpg
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from . import (
    apirequest as _apirequest,
    app_state as _app_state,
    auth as _auth,
    db as _db,
    error as _error,
    main_tx as _main_tx,
    plan as _plan,
    query as _query,
    response as _response,
    schemacache as _schemacache,
)
from .schemacache.relationship import Cardinality
from .version import docs_version, pretty_version
from . import logger as _logger


def _pg_error_status(authed: bool, code: str, message: str) -> int:
    """Port of ``Error.mapSQLtoHTTP`` — map a PG SQLSTATE + message to an HTTP
    status. ``authed`` (a role was impersonated) gates 42501 → 403 vs 401."""
    c = code
    m = message
    if c.startswith("08"): return 503
    if c.startswith("09"): return 500
    if c.startswith("0L"): return 403
    if c.startswith("0P"): return 403
    if c == "23503": return 409  # foreign_key_violation
    if c == "23505": return 409  # unique_violation
    if c == "25006": return 405  # read_only_sql_transaction
    if c == "21000":
        return 400 if m.endswith("requires a WHERE clause") else 500
    if c == "22023":
        return 401 if (m.startswith("role") and m.endswith("does not exist")) else 400
    if c.startswith("25"): return 500
    if c.startswith("28"): return 403
    if c.startswith("2D"): return 500
    if c.startswith("38"): return 500
    if c.startswith("39"): return 500
    if c.startswith("3B"): return 500
    if c.startswith("40"): return 500
    if c == "53400": return 500
    if c.startswith("53"): return 503
    if c.startswith("54"): return 500
    if c.startswith("55"): return 500
    if c == "57P01": return 503
    if c.startswith("57"): return 500
    if c.startswith("58"): return 500
    if c.startswith("F0"): return 500
    if c.startswith("HV"): return 500
    if c == "P0001": return 400
    if c.startswith("P0"): return 500
    if c.startswith("XX"): return 500
    if c == "42883":
        return 406 if m.startswith("function xmlagg(") else 404
    if c == "42P01": return 404
    if c == "42P17": return 500
    if c == "42501":
        return 403 if authed else 401
    if c.startswith("PT"):
        try:
            return int(c[2:])
        except ValueError:
            return 500
    return 400  # default (port of the ``_ -> HTTP.status400``)


def build_app(state: _app_state.AppState) -> FastAPI:
    """Build the main API FastAPI app — port of ``postgrest`` (Wai Application).

    Auto OpenAPI/docs are disabled (PORTING_PLAN §3.4): PostgREST serves its
    own schema-driven OpenAPI, not FastAPI's route-derived one.
    """
    app = FastAPI(
        title="PostgREST",
        version=pretty_version(),
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.api_route(
        "/{path:path}",
        methods=["GET", "POST", "PATCH", "PUT", "DELETE", "HEAD", "OPTIONS"],
        include_in_schema=False,
    )
    async def catch_all(request: Request, path: str) -> Response:
        conf = _app_state.get_config(state)
        scache = _app_state.get_schema_cache(state)
        resp: Response | None = None
        auth_role: str | None = None
        try:
            if scache is None:
                # Haskell ``NoSchemaCacheError`` (PGRST002) → 503 + Retry-After.
                resp = JSONResponse(
                    {"code": "PGRST002", "message": "Schema cache not loaded"},
                    status_code=503,
                    media_type="application/json; charset=utf-8",
                    headers={"Retry-After": "1"},
                )
                return resp

            # --- Auth (slice: anon role, no JWT) -----------------------------
            import time as _time
            _t0 = _time.perf_counter()
            auth_header = request.headers.get("authorization")
            token = (
                auth_header.removeprefix("Bearer ").encode()
                if auth_header
                else None
            )
            auth_result = _auth.get_auth_result(state, token)
            auth_role = auth_result.role or None
            _t_jwt = _time.perf_counter()

            # --- ApiRequest --------------------------------------------------
            prefs = _apirequest.user_preferences(conf, request)
            body_bytes = await request.body()
            api_req = _apirequest.user_api_request(conf, prefs, request, body_bytes)
            _t_parse = _time.perf_counter()

            # GET / → OpenAPI root (port of ``InspectPlan``).
            if api_req.action.kind is _apirequest.types.ActionKind.ROOT:
                import json as _json
                from .response.openapi import build_openapi

                doc = build_openapi((pretty_version(), docs_version()), conf, scache)
                body = _json.dumps(doc, separators=(",", ":")).encode("utf-8")
                resp = Response(
                    content=body, status_code=200,
                    headers={
                        "Content-Type": "application/openapi+json; charset=utf-8",
                        "Content-Length": str(len(body)),
                    },
                )
                return resp

            # --- Plan → Query → MainTx → Response ----------------------------
            read_plan = _plan.action_plan(api_req, conf, scache)
            # Legacy target-name deprecation WARNING (port of ``App.hs``
            # ``legacyWarnings`` → ``LegacyTargetNameWarningObs``): emitted when
            # ``url-use-legacy-target-names`` is on + an embed was referenced by
            # its relation name despite having an alias.
            warns = getattr(read_plan, "legacy_warnings", None) or []
            if warns and conf.url_use_legacy_target_names:
                hint = ", ".join(f"`{n}` to `{a}`" for n, a in warns)
                _logger.log_observation(
                    "WARNING: Embedded resource was referenced by relation name even though it has an alias. This is deprecated and will stop working in a future release."
                )
                qstr = ("?" + request.url.query) if request.url.query else ""
                _logger.log_observation(
                    f"Update filters, orders or limits that use {hint} in `GET {request.url.path}{qstr}`"
                )
            main_q = _query.main_query(read_plan, conf, api_req, auth_result, None)
            _t_plan = _time.perf_counter()
            result = await _main_tx.main_tx(
                main_q, conf, auth_result, api_req, read_plan, scache, state
            )
            _t_tx = _time.perf_counter()
            pgrst = _response.action_response(
                result,
                read_plan,
                api_req,
                (pretty_version(), docs_version()),
                conf,
                scache,
            )
            _t_resp = _time.perf_counter()
            _headers = dict(pgrst.headers)
            if conf.server_timing_enabled:
                _headers["Server-Timing"] = (
                    f"jwt;dur={(_t_jwt - _t0):.1f}, "
                    f"parse;dur={(_t_parse - _t_jwt):.1f}, "
                    f"plan;dur={(_t_plan - _t_parse):.1f}, "
                    f"transaction;dur={(_t_tx - _t_plan):.1f}, "
                    f"response;dur={(_t_resp - _t_tx):.1f}"
                )
            resp = Response(
                content=pgrst.body, status_code=pgrst.status, headers=_headers
            )
            return resp
        except _error.PostgrestError as exc:
            # Pipeline-rejected request (unknown table, bad range, …).
            _extra = dict(getattr(exc, "headers", []) or [])
            resp = JSONResponse(
                _error.error_response(exc),
                status_code=exc.status,
                media_type="application/json; charset=utf-8",
                headers=_extra or None,
            )
            return resp
        except asyncpg.PostgresError as exc:
            # Map PG errors to HTTP (port of ``Error.mapSQLtoHTTP``). The
            # ``authed`` flag (a role was impersonated) gates 42501 → 403/401.
            sqlstate = getattr(exc, "sqlstate", None) or ""
            message = getattr(exc, "message", str(exc))
            # ``authed`` = the impersonated role differs from the anon role (port
            # of ``Just authRole /= configDbAnonRole``) — gates 42501 → 403/401.
            authed = bool(auth_role) and auth_role != conf.db_anon_role
            status = _pg_error_status(authed, sqlstate, message)
            # Any 401 (e.g. 42501 insufficient-privilege when not authed) carries
            # ``WWW-Authenticate: Bearer`` (port of ``Error.headers`` fallback).
            _h = {"WWW-Authenticate": "Bearer"} if status == 401 else None
            resp = JSONResponse(
                {
                    "code": sqlstate or "PGRSTXXX",
                    "details": getattr(exc, "detail", None),
                    "hint": getattr(exc, "hint", None),
                    "message": message,
                },
                status_code=status,
                media_type="application/json; charset=utf-8",
                headers=_h,
            )
            return resp
        finally:
            # Access log (port of ``ResponseObs`` → ``apacheFormat``) — emitted
            # for every response, gated by ``should_log_response`` (log-level +
            # status). Errors (500/404/…) log here too, not just the success path.
            if resp is not None:
                body_size = len(resp.body) if getattr(resp, "body", None) else 0
                _logger.log_access(
                    conf, request.client.host if request.client else "-",
                    auth_role, request.method,
                    request.url.path + ("?" + request.url.query if request.url.query else ""),
                    request.scope.get("http_version", "1.1"),
                    resp.status_code, body_size,
                    request.headers.get("referer", ""), request.headers.get("user-agent", ""),
                )

    return app


# ---------------------------------------------------------------------------
# Host binding — port of ``Network.escapeHostName`` / streaming-commons
# ``HostPreference``. Used for uvicorn's ``host`` argument.
# ---------------------------------------------------------------------------


def bind_host(host: str) -> str:
    """Translate a PostgREST host preference to a bind address.

    ``*4``/``!4`` → all IPv4 (``0.0.0.0``); ``*6``/``!6`` → all IPv6 (``::``);
    ``*`` → dual-stack (``::``); anything else is treated literally.
    """
    return {
        "*": "::",
        "*4": "0.0.0.0",
        "!4": "0.0.0.0",
        "*6": "::",
        "!6": "::",
    }.get(host, host)




def _server_addresses(conf) -> list[tuple[str, str]]:
    """Compute the (kind, address) pairs to announce as listening.

    TCP → ``host:port`` (IPv6 bracketed); unix socket → the path. Mirrors
    ``Network.resolveSocketToAddress``.
    """
    out: list[tuple[str, str]] = []

    def tcp(host: str, port: int) -> str:
        return f"[{host}]:{port}" if ":" in host else f"{host}:{port}"

    if conf.server_unix_socket:
        out.append(("api", conf.server_unix_socket))
    else:
        out.append(("api", tcp(bind_host(conf.server_host), conf.server_port)))
    if conf.admin_server_unix_socket:
        out.append(("admin", conf.admin_server_unix_socket))
    elif conf.admin_server_port is not None:
        out.append(("admin", tcp(bind_host(conf.admin_server_host or conf.server_host),
                                 conf.admin_server_port)))
    return out

# ---------------------------------------------------------------------------
# Server entry — port of ``App.run``.
# ---------------------------------------------------------------------------


def _server_configs(state: _app_state.AppState) -> list[uvicorn.Config]:
    conf = _app_state.get_config(state)
    log_level = "warning"  # suppress uvicorn; PostgREST emits its own logs
    configs: list[uvicorn.Config] = []

    # Main API server.
    if conf.server_unix_socket:
        configs.append(
            uvicorn.Config(
                build_app(state),
                uds=conf.server_unix_socket,
                log_level=log_level, access_log=False,
                server_header=False,
                headers=[("server", f"postgrest/{pretty_version()}")],
            )
        )
    else:
        configs.append(
            uvicorn.Config(
                build_app(state),
                host=bind_host(conf.server_host),
                port=conf.server_port,
                log_level=log_level, access_log=False,
                server_header=False,
                headers=[("server", f"postgrest/{pretty_version()}")],
            )
        )

    # Admin server (only if a socket or port is configured).
    if conf.admin_server_unix_socket:
        configs.append(
            uvicorn.Config(
                build_admin_app(state),
                uds=conf.admin_server_unix_socket,
                log_level=log_level, access_log=False,
                server_header=False,
            )
        )
    elif conf.admin_server_port is not None:
        configs.append(
            uvicorn.Config(
                build_admin_app(state),
                host=bind_host(conf.admin_server_host or conf.server_host),
                port=conf.admin_server_port,
                log_level=log_level, access_log=False,
                server_header=False,
            )
        )

    return configs


async def _bootstrap(state: _app_state.AppState) -> None:
    """Create the pool + load the schema cache.

    Mirrors ``AppState.init`` (pool) + ``schemaCacheLoader`` + the startup
    ``waitForSchemaCacheInit``. When ``db-config`` is on, applies the in-DB
    ``pgrst.*`` role GUCs (+ ``db-pre-config`` function) over the env/file
    config before loading the schema cache (port of ``readInDbConfig``).
    """
    conf = _app_state.get_config(state)
    state.pool = await _db.create_pool(conf)
    _logger.log_pool_init(conf.db_pool)

    if conf.db_config:
        from .config.database import apply_in_db_config, query_db_settings
        env_pre_config = conf.db_pre_config
        # Pass 1: pre-config function from the env/file config (may be None).
        settings = await query_db_settings(state.pool, env_pre_config)
        conf = apply_in_db_config(conf, settings)
        # Pass 2: if the in-DB settings set db-pre-config (a role GUC), call it
        # so its ``set_config('pgrst.…')`` overrides take effect.
        if conf.db_pre_config and conf.db_pre_config != env_pre_config:
            settings2 = await query_db_settings(state.pool, conf.db_pre_config)
            conf = apply_in_db_config(conf, settings2)
        _app_state.put_config(state, conf)

    # Per-role DB settings (port of ``queryRoleSettings``) — applied per-request
    # by ``main_tx`` via ``set_config`` (``roleSettingsSql``).
    from .config.database import query_role_settings as _query_role_settings
    conf.role_settings = await _query_role_settings(state.pool)
    _app_state.put_config(state, conf)

    import time as _time
    async with state.pool.acquire() as _c:
        pg_ver = await _c.fetchval("SELECT current_setting('server_version')")
    _logger.log_db_connected(pg_ver or "PostgreSQL")
    _t0 = _time.perf_counter()
    scache = await _schemacache.query_schema_cache(conf, state.pool)
    _ms = (_time.perf_counter() - _t0) * 1000
    _logger.log_schema_cache_queried(_ms)
    _n_tables = len(scache.tables)
    _n_rels = sum(len(v) for v in scache.relationships_by_source.values())
    _n_rpcs = sum(len(v) for v in scache.routines.values())
    _logger.log_schema_cache_loaded(
        f"{_n_tables} Relations, {_n_rels} Relationships, {_n_rpcs} RPCs, 0 Domain Representations, 0 Media Type Handlers, 0 Timezones",
        _ms,
    )
    _app_state.put_schema_cache(state, scache)
    # Metrics (port of ``Metrics.observationMetrics`` SchemaCacheLoadedObs):
    state.schema_cache_loads_success += 1
    state.schema_cache_query_time_seconds = _ms / 1000.0


async def _shutdown(state: _app_state.AppState) -> None:
    """Drain the pool on shutdown (Haskell ``AppState.destroy`` closes pool)."""
    pool = state.pool
    if pool is not None:
        await pool.close()
        state.pool = None



async def _retry_bootstrap(state: _app_state.AppState) -> None:
    """Background connection worker (port of ``AppState`` connWorker).

    Retries the pool + schema-cache load with exponential backoff (cap 32s)
    after a startup failure, so the server serves 503 (PGRST002) until the DB
    is reachable again.
    """
    import time as _time
    delay = 1
    while _app_state.get_schema_cache(state) is None:
        await asyncio.sleep(delay)
        try:
            await _bootstrap(state)
        except Exception as exc:  # noqa: BLE001 — keep retrying
            _logger.log_observation(f"Failed to load the schema cache: {exc}")
            delay = min(delay * 2, 32)
        else:
            delay = 1

async def _serve_all(servers: list[uvicorn.Server]) -> None:
    # Let the first server install signal handlers; suppress on the rest to
    # avoid double-registration of SIGINT/SIGTERM.
    for idx, server in enumerate(servers):
        if idx > 0:
            server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
    try:
        await asyncio.gather(*(s.serve() for s in servers))
    except asyncio.CancelledError:
        pass


def run(state: _app_state.AppState) -> None:
    """Port of ``App.run`` — bootstrap, serve main + admin, drain on shutdown."""
    _logger.log_starting()
    servers = [uvicorn.Server(c) for c in _server_configs(state)]
    if not servers:
        sys.stderr.write("postgrest: no server socket configured\n")
        raise SystemExit(1)

    # Emit "API/Admin server listening on …" (port of AppServerAddressObs/
    # AdminStartObs). Addresses mirror Network.resolveSocketToAddress.
    _conf = _app_state.get_config(state)
    _addrs = _server_addresses(_conf)
    for kind, addr in _addrs:
        if kind == "api":
            _logger.log_api_listening(addr)
        else:
            _logger.log_admin_listening(addr)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    bg_tasks: list = []

    # Bootstrap (pool + schema cache). On failure, serve with an empty cache
    # (port of ``App.run``: the initial load attempt completes regardless, then
    # the main socket binds; /ready returns 503 until the cache loads). A
    # background retry worker re-attempts until success.
    try:
        loop.run_until_complete(_bootstrap(state))
    except Exception as exc:  # noqa: BLE001
        _logger.log_observation(f"Failed to load the schema cache: {exc}")
    if _app_state.get_schema_cache(state) is None and _conf.db_pool_automatic_recovery:
        bg_tasks.append(loop.create_task(_retry_bootstrap(state)))
    if _app_state.get_schema_cache(state) is None and not _conf.db_pool_automatic_recovery:
        sys.exit(1)

    # Listener (NOTIFY reload) — port of ``Listener.runListener``. Runs in the
    # background on the same loop so asyncpg's notification callbacks fire.
    from .listener import reload_config as _reload_config
    from .listener import reload_schema_cache as _reload_scache
    from .listener import run_listener as _run_listener
    if _conf.db_channel_enabled:
        bg_tasks.append(loop.create_task(_run_listener(state)))

    def _stop(*_: object) -> None:
        for s in servers:
            s.should_exit = True

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _stop)
        except NotImplementedError:
            pass  # Windows — falls back to KeyboardInterrupt.
    # SIGUSR2 → reload config (re-read file + in-DB config + role settings +
    # clear JWT cache); SIGUSR1 → reload schema cache (port of
    # ``Unix.installSignalHandlers`` usr2/usr1).
    for sig, fn in (
        (signal.SIGUSR2, lambda: loop.create_task(_reload_config(state))),
        (signal.SIGUSR1, lambda: loop.create_task(_reload_scache(state))),
    ):
        try:
            loop.add_signal_handler(sig, fn)
        except (NotImplementedError, AttributeError, ValueError):
            pass

    try:
        loop.run_until_complete(_serve_all(servers))
    finally:
        for _t in bg_tasks:
            _t.cancel()
        if bg_tasks:
            loop.run_until_complete(asyncio.gather(*bg_tasks, return_exceptions=True))
        loop.run_until_complete(_shutdown(state))
        loop.close()


def dump_schema(state: _app_state.AppState) -> str:
    """Port of ``CLI.dumpSchema`` — query the schema cache + emit JSON matching
    the Haskell ``SchemaCache`` ``ToJSON`` (dbTables, dbRelationships, dbRoutines,
    dbRepresentations, dbMediaHandlers, dbTimezones). Key order is irrelevant —
    the io test re-dumps via ``yaml.dump`` which sorts keys.
    """
    import asyncio
    import json as _json
    from . import db as _db
    from . import schemacache as _schemacache

    conf = _app_state.get_config(state)

    async def _load() -> object:
        pool = await _db.create_pool(conf)
        try:
            return await _schemacache.query_schema_cache(conf, pool)
        finally:
            await pool.close()

    scache = asyncio.new_event_loop().run_until_complete(_load())

    def _qi(qi) -> dict:
        return {"qiSchema": qi.schema, "qiName": qi.name}

    def _col(c) -> dict:
        return {
            "colName": c.name, "colDescription": c.col_description,
            "colNullable": c.nullable, "colType": c.coltype,
            "colNominalType": c.col_nominal_type, "colMaxLen": c.col_max_len,
            "colDefault": c.col_default, "colEnum": c.col_enum,
        }

    def _table(t) -> dict:
        return {
            "tableSchema": t.qi.schema, "tableName": t.qi.name,
            "tableDescription": t.table_description, "tableIsView": t.table_is_view,
            "tableInsertable": t.table_insertable, "tableUpdatable": t.table_updatable,
            "tableDeletable": t.table_deletable, "tablePKCols": t.pk_cols,
            "tableColumns": {c.name: _col(c) for c in t.columns},
        }

    db_tables = [[_qi(qi), _table(t)] for qi, t in scache.tables.items()]

    def _card(rel) -> dict:
        base = {"relCons": rel.constraint_name,
                "relColumns": [[c, fc] for c, fc in rel.rel_columns]}
        if rel.cardinality is Cardinality.M2O:
            base["tag"] = "M2O"
        elif rel.cardinality is Cardinality.O2M:
            base["tag"] = "O2M"
        elif rel.cardinality is Cardinality.O2O:
            base["tag"] = "O2O"
        elif rel.cardinality is Cardinality.M2M:
            base["tag"] = "M2M"
            if rel.junction is not None:
                base["relCons2"] = rel.junction.cons_target
                base["relFColumns"] = [[c, fc] for c, fc in rel.junction.fcols]
                base["relColumns"] = [[c, fc] for c, fc in rel.junction.cols_source]
                base["relThrough"] = _qi(rel.junction.table)
        return base

    def _rel(r) -> dict:
        return {
            "relCardinality": _card(r),
            "relFTableIsView": False, "relForeignTable": _qi(r.rel_foreign_table),
            "relIsSelf": r.rel_is_self, "relTable": _qi(r.rel_table),
            "relTableIsView": False, "tag": "Relationship",
        }

    # dbRelationships is a HashMap keyed by (QualifiedIdentifier, Schema) → [Relationship].
    rel_map: dict[tuple, list] = {}
    for qi, rels in scache.relationships_by_source.items():
        rel_map.setdefault((qi, qi.schema), []).extend(rels)
    db_rels = [[[_qi(qi), schema], [_rel(r) for r in rels]] for (qi, schema), rels in rel_map.items()]

    def _routine(r) -> dict:
        # Best-effort port of ``Routine`` ToJSON (pdDescription/volatility/
        # returnType shape are partial — full parity deferred).
        return {
            "pdSchema": r.qi.schema, "pdName": r.qi.name, "pdDescription": None,
            "pdParams": [{"ppName": p.name, "ppType": p.param_type,
                          "ppTypeMaxLength": "", "ppReq": p.required, "ppVar": p.variadic}
                         for p in r.params],
            "pdReturnType": {"tag": "SetOf" if r.returns_setof else "Single",
                             "contents": {"tag": "Scalar" if r.returns_scalar else "Composite",
                                          "contents": r.ret_type}},
            "pdVolatility": "Volatile", "pdHasVariadic": r.has_variadic,
            "pdFuncSettings": [[n, v] for n, v in r.func_settings],
        }

    db_routines = [[_qi(qi), [_routine(r) for r in routs]] for qi, routs in scache.routines.items()]

    doc = {
        "dbTables": db_tables,
        "dbRelationships": db_rels,
        "dbRoutines": db_routines,
        "dbRepresentations": {},
        "dbMediaHandlers": [],
        "dbTimezones": scache.timezones,
    }
    return _json.dumps(doc, separators=(",", ":"))


# Late import to avoid a cycle: ``admin`` imports ``app_state`` + ``config``.
from .admin import build_admin_app  # noqa: E402

__all__ = ["bind_host", "build_app", "dump_schema", "run"]