# PostgREST-py — Developer Onboarding

A module-by-module contributor's guide to the Python port of PostgREST.

**Document type (Diátaxis):** *Explanation* — understanding-oriented, not
task-oriented. The companion *Tutorial* for your first contribution is the
final section ("Make your first change"). The *Reference* is `PORTING_PLAN.md`
(phase plan + Haskell→Python mapping) and each module's docstring. The *How-to*
is `README.md` (run the server) + `scripts/` (differential battery).

**Audience:** engineer who can read Python and SQL, knows what an HTTP API is,
and wants to contribute to the port. No Haskell required — but every module
cross-references its Haskell source (`src/PostgREST/...`) so you can diff the
port against the oracle when behaviour is unclear.

---

## 0. What you are looking at

PostgREST is a standalone HTTP server that turns an existing PostgreSQL database
into a REST API. No ORM, no hand-written handlers: every request is parsed into
an AST, turned into parameterised SQL, executed in a short-lived transaction,
and the result is shaped into JSON. The schema itself (which tables exist,
their columns, foreign keys, functions) is introspected once at startup into an
in-memory **schema cache** — that cache *is* the routing table and the type
system.

`postgrest_py/` is a **behaviour-parity port** of the Haskell original
(`src/PostgREST/`, ~12k LOC, 57 modules). Same HTTP semantics, same `PGRST_*`
config/env, same CLI flags, same PGRST error codes/JSON, same `.conf` syntax —
drop-in binary replacement. Performance parity is explicitly **not** a goal.

The port is **async-first** (asyncpg + FastAPI/Starlette + Uvicorn) and uses
**Pydantic v2** for the config record. Internal ADTs (request, plan, schema
cache, error) are plain `dataclass`/`Enum` records mirroring Haskell's `data` —
not OOP. Free functions take `state` as an explicit first argument, mirroring
Haskell's `AppState.getConfig appState`. Keep this style when contributing.

The reference oracle for validation is the published `postgrest/postgrest:latest`
Docker image running side-by-side against the same DB (see §"Development
environment" below). Every increment is checked by diffing the two responses.

---

## 1. The request pipeline (the spine — read this first)

Every HTTP request to the main socket flows through exactly six stages. Every
module in the package exists to serve one of them or to keep their shared state
current. Memorise this diagram; the rest of the doc just walks it.

```
HTTP request
   │
   ▼  app.py  catch_all("/{path:path}")   — single dynamic route, no static routes
1. Auth     get_auth_result(state, token)        → AuthResult{role, claims}      auth/
2. ApiRequest user_api_request(conf, prefs, req) → ApiRequest                    apirequest/
3. Plan     action_plan(api_req, conf, scache)   → WrappedReadPlan | MutateReadPlan | CallReadPlan   plan/
4. Query    main_query(plan, conf, api_req, auth) → MainQuery{sql, params, role}   query/
5. MainTx   main_tx(main_q, …)                    → ResultSet{body, totals, guc_*}     main_tx.py
6. Response action_response(result, plan, …)     → PgrstResponse{status, headers, body}   response/
   │
   ▼  Starlette Response → wire
```

Three **rejection points** return an error without reaching the DB:
`ApiRequest` (parse failure → `ApiRequestError`, PGRST1XX/400),
`Plan` (unknown table / no relationship → `SchemaCacheError`/`NoRelBetween`,
PGRST2XX/404), `MainTx` (DB/transaction error → mapped PG SQLSTATE → HTTP).

`app.py` wraps the whole pipeline in `try/except`:
`PostgrestError` subclasses → PGRST JSON; `asyncpg.PostgresError` →
`_pg_error_status` (port of `Error.mapSQLtoHTTP`) → HTTP status; access log
emitted in `finally` for every response (Apache format, gated by `log_level`).

The pipeline is **stateless per request**: the only shared mutable things it
touches are `AppState` (config + schema cache + pool + JWT cache) and the
asyncpg pool. Both are read-only from the request path; reload happens on a
separate Listener task (§6).

---

## 2. Module map

```
postgrest_py/
├── __main__.py            entry: line-buffer stdio → cli.main
├── cli.py                 CLI.hs          — argparse: run / dump-config / dump-schema / ready
├── app.py                 App.hs          — ASGI app, pipeline compose, bootstrap/serve/shutdown
├── app_state.py           AppState.hs     — AppState dataclass + loaders (state passed explicitly)
├── config/                Config.hs
│   ├── __init__.py        AppConfig (BaseSettings) + read_app_config/to_text/example
│   └── database.py        Config/Database.hs — in-DB db-config + role settings queries
├── apirequest/            ApiRequest.hs + ApiRequest/*
│   ├── __init__.py        user_api_request — path/method/schema/range → ApiRequest
│   ├── types.py           ADTs: Action, Mutation, SelectItem, Filter, LogicTree, OrderTerm, JsonOp…
│   ├── query_params.py    QueryParams.hs — recursive-descent parser for the query DSL
│   ├── preferences.py     Preferences.hs — Prefer: header
│   └── payload.py         Payload.hs — request body → ProcessedJSON (raw bytes + key set)
├── plan/                  Plan.hs + Plan/*
│   ├── __init__.py        action_plan — ApiRequest + SchemaCache → AST
│   ├── read_plan.py       ReadPlan.hs — WrappedReadPlan + Embed forest
│   ├── mutate_plan.py     MutatePlan.hs — Insert/Update/Delete + MutateReadPlan
│   └── call_plan.py       CallPlan.hs — CallReadPlan (routine + args + range)
├── query/                 Query.hs + Query/*
│   ├── __init__.py        main_query — dispatch on plan type → MainQuery
│   ├── sql_fragment.py    SqlFragment.hs — SECURITY-CRITICAL: escape_ident, operator→SQL, Snippet
│   ├── read_builder.py    QueryBuilder.readPlanToQuery — recursive LATERAL embedding SQL
│   ├── mutate_builder.py  QueryBuilder.mutatePlanToQuery — json_to_recordset INSERT/UPDATE
│   ├── call_builder.py    QueryBuilder.callPlanToQuery — RPC named-arg SQL + return-kind shaping
│   └── statements.py      Statements.hs — assemble source-CTE + outer SELECT (totals/GUC)
├── schemacache/           SchemaCache.hs + SchemaCache/*
│   ├── __init__.py        SchemaCache dataclass + query_schema_cache (pg_catalog)
│   ├── identifiers.py     Identifiers.hs — QualifiedIdentifier + escape_ident (SECURITY)
│   ├── relationship.py    Relationship.hs — Relationship/Junction/Cardinality
│   └── routine.py         Routine.hs — Routine/RoutineParam/RetKind
├── auth/                  Auth.hs + Auth/*
│   ├── __init__.py        get_auth_result + JWT cache facade
│   ├── jwt.py             Jwt.hs — HS/RS verify, claim validation, error mapping
│   └── types.py           AuthResult{role, claims}
├── response/              Response.hs + Response/*
│   ├── __init__.py        action_response — ResultSet → PgrstResponse + GUC overrides
│   └── openapi.py         OpenAPI.hs — Swagger 2.0 from schema cache
├── error/                 Error.hs + Error/Types.hs — PGRST error hierarchy + JSON shape
├── main_tx.py             MainTx.hs — tx orchestration, role/claims GUCs, ResultSet decode
├── media_type.py          MediaType.hs — media-type enum + Accept negotiation
├── range_query.py         RangeQuery.hs — Range header ↔ limit/offset, content-range
├── listener.py            Listener.hs — asyncpg LISTEN/NOTIFY → debounced reload
├── admin.py               Admin.hs — admin socket: /liveness /ready /config /metrics
├── logger.py              Logger.hs — Apache access log + observation events
└── db.py                  (hasql facade) — asyncpg create_pool wrapper
```

The size drivers (and where to spend reading time): `apirequest/query_params.py`
(864 LOC, the DSL parser), `app.py` (640), `config/__init__.py` (357),
`query/sql_fragment.py` (351), `schemacache/__init__.py` (363),
`apirequest/types.py` (417), `plan/__init__.py` (445).

---

## 3. Module deep dives

Each module below covers: **feature** (what it does), **tech** (how the
underlying mechanism works), **data flow** (what goes in/out), **architecture
fit** (where it sits in the pipeline and why).

### 3.1 `config/` — Configuration

**Feature:** Load PostgREST config from env vars (`PGRST_*`), a `.conf` file,
and in-DB `db-config`; produce a validated `AppConfig` record. Three CLI
subcommands consume it: `run` (serve), `dump-config` (print resolved config),
`dump-schema` (print schema cache as JSON).

**Tech:** `AppConfig` subclasses `pydantic_settings.BaseSettings` with
`env_prefix="PGRST_"`, so `db_anon_role` maps to `PGRST_DB_ANON_ROLE`
automatically — that single mapping replaces ~800 LOC of Haskell
`optparse-applicative` + `configurator-pg` boilerplate. The `.conf` syntax
(key = value, `#` comments, no quotes for most values) is parsed by a small
custom parser fed into BaseSettings as a settings source. In-DB config and
role-isolation settings come from `config/database.py`, which issues the
`db-config` + role-settings queries over the pool at startup/reload.

**Data flow:** env + optional `.conf` path → `read_app_config()` →
`AppConfig` (immutable-ish record). `AppConfig` is stored on `AppState.conf`
and read by every pipeline stage that needs config (which is all of them).
SIGUSR2 / NOTIFY `reload config` re-reads the file + re-queries DB settings and
swaps `state.conf` in place.

**Architecture fit:** Pure data — no request path touches the DB to read
config. Config is the *first* thing loaded at bootstrap and the thing reload
invalidates. Keep all feature flags reachable as `AppConfig` fields; never
read env vars directly elsewhere (breaks reload + test isolation).

### 3.2 `schemacache/` — Schema introspection

**Feature:** Build an in-memory map of everything PostgREST exposes: tables
and views, columns with PostgreSQL types and nullability, primary keys,
foreign-key relationships (incl. M2M junction detection), functions and their
parameters/return kinds. This cache is the routing table and the type system —
without it, the pipeline cannot resolve a path to a table or a filter value to
a column type.

**Tech:** `query_schema_cache()` issues a batch of `pg_catalog` / `information_schema`
queries (the same ones `SchemaCache.hs` issues): `pg_attribute` + `format_type`
for columns, `pg_constraint` for PKs/FKs, `pg_proc` + `pg_namespace` for routines.
Results are assembled into `Table` / `Column` / `Relationship` / `Routine`
dataclasses. M2M relationships are *synthesised* in `addM2MRels`: a junction
table holding two FKs whose columns are a subset of its PK links a source to a
target; the `Junction` carries the swapped join columns so the query builder
can render `junction.<jc> = <source>.<sc>` directly.

**Data flow:** `AppConfig` (schemas to expose, pg version) + pool →
`query_schema_cache()` → `SchemaCache` stored on `AppState.schema_cache`.
`Plan` reads it to resolve paths/relationships; `Query` reads it for column
types (casting); `Response/OpenAPI` reads it to build the spec.

**Architecture fit:** Loaded once at bootstrap, reloaded on NOTIFY `reload
schema` (debounced). The request path treats it as read-only. **This is the
single most important module to understand** — every downstream decision
(“does this table exist?”, “is `client_id` a FK to `clients`?”, “is
`get_work_mem` a function returning scalar?”) is a lookup against it.

### 3.3 `schemacache/identifiers.py` — Identifier escaping (SECURITY-CRITICAL)

**Feature:** `QualifiedIdentifier` (schema.table) + `escape_ident` — the only
function allowed to put a request-derived name into a SQL string. Double
quotes the identifier and doubles any embedded double-quote, exactly like
Haskell's `escapeIdent`.

**Tech:** A request-derived table/column name reaching a query string unescaped
is a SQL-injection hole. Every identifier from the URL path or `select` goes
through `escape_ident` first; every *value* is sent as an asyncpg parameter
(`$n`), never interpolated. `from_qualified(qi)` renders
`"schema"."table"` for a `FROM` clause.

**Data flow:** any module building SQL calls `escape_ident(name)` for
identifiers and `_append_param(params, value)` for values. The `Snippet`
convention (sql string with `$n` + parallel `params` list) keeps the two
concerns separated; composition appends params in order.

**Architecture fit:** Not a pipeline stage — a utility used by `query/` and
`plan/`. When contributing SQL generation, *always* route identifiers through
here and values through params. This is the one module where extra review +
property tests are warranted before any DB use.

### 3.4 `apirequest/` — Request parsing

**Feature:** Turn a raw HTTP request into the `ApiRequest` record: which
schema/table (or `rpc/<name>`), which HTTP-method-implied action (read /
insert / update / delete / upsert / call), the parsed query-string DSL
(`select`, filters, `order`, `limit`/`offset`, `and`/`or`/`not`, `embed`,
`on_conflict`, `columns`), the `Prefer:` header, the request body, the
content-negotiated media type, and the top-level range (intersection of
`Range:` header and `?limit`/`?offset`).

**Tech:**
- `apirequest/__init__.py` (`user_api_request`) wires the helpers: `getResource`
  (`[]` → OpenAPI root, `[t]` → relation, `["rpc", n]` → routine), `getAction`
  (method × resource → `Action`), `getSchema` (`Accept-Profile` /
  `Content-Profile` header else first `db-schemas`), `getRanges` (range
  intersection; `?limit=0` → empty range).
- `apirequest/query_params.py` is the big one (864 LOC). Haskell uses Parsec
  combinators; the port is a **hand-written recursive-descent parser** that
  mirrors each grammar production (`pFieldForest`, `pTreePath`, `pOpExpr`,
  `pOrder`, `pLogicTree`, `pColumns`). Read the module docstring for the exact
  grammar (field-name charset, JSON path `->`/`->>` with negative indices,
  `alias:field->jp::cast.agg()::aggcast`, embeds `rel(...)` / `...rel(...)`
  with `!hint`/`!inner`/`!left`, filter op families).
- `apirequest/types.py` holds the ADTs the parser produces:
  `SelectItem`/`SelectField`, `Filter`, `OpExpr`, `Operation` (+ the operator
  enums), `LogicTree`, `OrderTerm`, `JsonOp`, `Mutation`, `Action`,
  `InvokeMethod`. These mirror `ApiRequest/Types.hs` 1:1.
- `apirequest/preferences.py` parses `Prefer:` into a `Preferences` record
  (count / return / resolution / handling / tx / max-affected).
- `apirequest/payload.py` parses the mutation body: `ProcessedJSON` keeps the
  **raw JSON bytes** (the mutate SQL feeds them to `json_to_recordset`) plus the
  set of column keys present, so the planner knows which columns are being
  written.

**Data flow:** `Request` + body bytes + `Preferences` + `AppConfig` →
`ApiRequest`. Consumed entirely by `Plan`.

**Architecture fit:** Rejection point #1. Any malformed query string, bad
range, unknown media type, or unsupported method → `ApiRequestError`
(PGRST1XX / 400) raised here, before the schema cache or DB is consulted. When
adding a new query-string feature, extend the parser *and* `types.py`
together; the plan/query stages consume the typed ADTs, not raw strings.

### 3.5 `plan/` — Plan AST (resolution against schema cache)

**Feature:** Take the parsed `ApiRequest` + `SchemaCache` and produce the
resolved AST the query builder consumes. For reads: `WrappedReadPlan`
(top-level select/where/order/range + a forest of `Embed`s). For mutations:
`MutateReadPlan` (an `Insert`/`Update`/`Delete` plus the `RETURNING`
projection). For RPC: `CallReadPlan` (routine + named args + range).

**Tech:** `plan/__init__.py::action_plan` dispatches on `api_req.action.kind`.
The interesting work is **relationship resolution** for embeds: each
`SelectRelation`/`SpreadRelation` from the query string is matched against the
schema cache's FK graph to find a `Relationship`; cardinality decides the shape
— to-one (M2O) → nested object, to-many (O2M / M2M) → array. The matched
relationship becomes an `Embed` carrying the FK join columns, the `!inner`
flag (INNER vs LEFT JOIN), and a recursive `child: WrappedReadPlan`. M2M adds
a `Junction` so the child `FROM` lists the junction and the child `WHERE`
carries both junction→child and junction→parent conditions.

**Data flow:** `ApiRequest` + `SchemaCache` + `AppConfig` → plan AST.
Consumed by `query/`.

**Architecture fit:** Rejection point #2. Unknown table, unknown embed, no FK
relationship between two resources, unknown RPC → `SchemaCacheError` /
`NoRelBetween` / `NotEmbedded` / `NoRpc` (PGRST2XX / 404) raised here. This is
where request intent meets database reality. When adding an embed feature,
extend `plan/read_plan.py` (`Embed`) and the resolution logic in
`plan/__init__.py`; keep the embed tree recursive (the query builder recurses
over it).

### 3.6 `query/` — SQL generation

**Feature:** Turn the plan AST into a `MainQuery{sql, params, role}` ready to
execute. Three builders (read/mutate/call) + the fragments they share + the
final statement assembly.

**Tech:**
- `query/sql_fragment.py` — the shared toolkit. `escape_ident`, the
  per-operator SQL (`=`, `<>`, `>`, `in (...)`, `is null`, `like`, `@@@` for
  FTS, …), `pg_fmt_logic_tree` (the `and`/`or`/`not` forest → SQL), order/limit
  fragments, `ROW_ALIAS` / `SOURCE_CTE` constants. Filter values use a
  **double-cast** `$n::text::<coltype>` because asyncpg types params strictly
  (unlike Haskell's `unknown` params that let PG infer) — asyncpg sees `text`
  (accepts a Python str) and PG coerces to the column type, faithfully
  reproducing PostgREST behaviour.
- `query/read_builder.py` — recursive embedding SQL. Each embed becomes a
  `LEFT/INNER JOIN LATERAL` of the child's read query. To-one:
  `row_to_json(<a>.*)::jsonb AS <name>` (null via LEFT JOIN). To-many:
  `SELECT json_agg(<a>)::jsonb AS <a> FROM (child) AS <a>` + parent select
  `COALESCE(<a>.<a>, '[]') AS <name>`. M2M adds the junction to the child
  `FROM`/`WHERE`. Spread (`...rel(...)`) flattens relation columns into the
  parent row instead of nesting.
- `query/mutate_builder.py` — INSERT/UPDATE/DELETE. The JSON body becomes
  typed rows via `json_to_recordset($body) AS _("col" <type>, ...)`. `ON
  CONFLICT` (upsert) + `Prefer: resolution` are supported; PUT pk-match uses
  the `where_` LogicTree.
- `query/call_builder.py` — RPC. Named args `"p" := $n::text::<paramtype>`
  (NULL for missing args). The result is shaped by return kind: scalar-single
  → `json_agg(pgrst_scalar)->0`, scalar-setof → `json_agg(pgrst_scalar)`,
  composite-setof → `json_agg(_postgrest_t)`, composite-single →
  `json_agg(_postgrest_t)->0`, void → bare `SELECT func(args)` (204).
- `query/statements.py` — final assembly. A source CTE (the recursive read /
  the mutate `… RETURNING`) wrapped by an outer
  `SELECT total_result_set, page_total, body, response_headers,
  response_status`. The two GUC columns let an RPC/pre-request function
  override the HTTP response (see §3.7).

**Data flow:** plan AST + `AppConfig` + `AuthResult` + `ApiRequest` →
`MainQuery`. Consumed by `main_tx`.

**Architecture fit:** Pure function of its inputs — no I/O, no shared state.
This makes it the easiest stage to unit-test (string-compare generated SQL
against the Haskell oracle). When adding SQL features, add the fragment in
`sql_fragment.py` and the composition in the relevant builder; never build SQL
strings in `plan/` or `main_tx`.

### 3.7 `main_tx.py` — Transaction orchestration

**Feature:** Execute the `MainQuery` in a transaction, set the request's
role/claims/search-path/role-settings as `SET LOCAL` GUCs, decode the result
row into a `ResultSet`, and roll back on `Prefer: tx=rollback`.

**Tech:** The GUC application order matches Haskell exactly: `searchPath` →
`roleSettings` → `role` → `claims` (as `request.jwt.claims` + per-claim
`request.jwt.claim.<name>` GUCs for RLS) → `method,path` → `headers` →
`cookies` → `timezone` → `funcSettings` (hoisted function-level GUCs) →
`appSettings`. Function settings are applied at the tx level so they affect
the count query and media-handler column transforms, not just the function
call. The result row carries `response_headers` / `response_status` (JSON
array of `{"Name":"value"}` and an int string) decoded here into
`ResultSet.guc_headers` / `guc_status` — a function setting
`set_config('response.status','201',true)` overrides the HTTP status, and
`response.headers` extends the response headers (name not already present).

**Data flow:** `MainQuery` + `AppConfig` + `AuthResult` + `ApiRequest` + plan +
schema cache + `AppState` (pool) → `ResultSet{table_total, query_total, body,
inserted, guc_headers, guc_status}`.

**Architecture fit:** The only stage that talks to PostgreSQL during a
request. Rejection point #3 — any `asyncpg.PostgresError` is caught in
`app.py` and mapped via `_pg_error_status`. Read-only actions use a read-only
tx; mutations commit unless `Prefer: tx=rollback`. When changing GUC
application, preserve the order above or RLS/role-settings tests break.

### 3.8 `response/` — HTTP response shaping

**Feature:** Turn `ResultSet` into `PgrstResponse{status, headers, body}`.
Compute status (200 full page / 206 partial / 201 created / 204 no content /
416 range not satisfiable), headers (`Content-Range`, `Content-Location`,
`Content-Type`, `Content-Length`, `Prefer-Applied`, `Location`, `Vary`, ETag
when applicable), and the body bytes (JSON / vendored singular+array JSON /
CSV / `text/plain` / OpenAPI). Apply GUC `response.headers`/`response.status`
overrides (port of `overrideStatusHeaders`).

**Tech:** `response/__init__.py::action_response` dispatches on the plan kind
and the negotiated media type. Range status + `Content-Range` come from
`range_query.range_status_header` / `content_range_h`. `Content-Location` uses
`_canonical_query` (port of `qsCanonical`) — params URL-encoded per RFC 3986
unreserved. `response/openapi.py` builds a Swagger 2.0 doc from the schema
cache (tables/views/paths/parameters/definitions); served at the API root for
`GET /` (the `InspectPlan`/`ROOT` action in `app.py`).

**Data flow:** `ResultSet` + plan + `ApiRequest` + version tuple + `AppConfig`
+ `SchemaCache` → `PgrstResponse`. `app.py` wraps it in a Starlette `Response`
and adds `Server-Timing` if enabled.

**Architecture fit:** Pure shaping — no I/O. When adding a media type or
header, extend `media_type.py` (enum + negotiation) and the relevant branch
here. Byte-parity with the Haskell oracle matters most here (io snapshot tests
enforce exact header names/values/body).

### 3.9 `auth/` — Authentication

**Feature:** `get_auth_result(state, token)` → `AuthResult{role, claims}`.
No `Authorization` header → configured anonymous role (or `JwtTokenRequired`
if none configured). Bearer token → verify JWT, extract role claim, populate
claims. JWT cache avoids re-verifying repeated tokens when
`jwt-cache-max-entries > 0`; `clear_jwt_cache` invalidates on secret reload.

**Tech:** `auth/jwt.py` handles HS256/384/512 with a symmetric secret (the
common spec/io case). Error mapping mirrors `Error.hs`: empty/short/bad
signature/algorithm → `JwtDecodeErr` (PGRST301 / 401); expired / not-yet-valid
/ `iat`-future / audience → `JwtClaimsErr` (PGRST303 / 401); secret missing →
`JwtSecretMissing` (PGRST300 / 500). RS/ES via JWK set is the remaining parity
gap (PORTING_PLAN #37; spec-suite only).

**Data flow:** `AppState` (config + JWT cache) + bearer token bytes →
`AuthResult`. `AuthResult.role` drives the `SET LOCAL ROLE` in `main_tx`;
`AuthResult.claims` drives the `request.jwt.claims` GUC (RLS).

**Architecture fit:** Pipeline stage #1, before `ApiRequest`. Stateless aside
from the optional JWT cache. When adding a JWT feature, keep the error→PGRST
code/status mapping in lock-step with `Error.hs`.

### 3.10 `error/` — Error model

**Feature:** A small exception hierarchy (`PostgrestError` base + subclasses)
carrying `code` / `status` / `message` / optional `headers`, plus
`error_response` rendering the PGRST JSON shape. The PGRST codes + HTTP
statuses mirror `Error.hs` (`ApiRequestError` → PGRST1XX/400,
`SchemaCacheError` → PGRST2XX/404, `AggregatesNotAllowed` → PGRST123/400,
`JwtSecretMissing` → PGRST300/500, `JwtDecodeErr` → PGRST301/401, etc.).

**Tech:** The Haskell original models every failure as a value of the `Error`
ADT; the port uses exceptions instead (idiomatic Python, async-compatible).
`app.py` has two catch sites: `PostgrestError` → PGRST JSON via `error_response`;
`asyncpg.PostgresError` → HTTP via `_pg_error_status` (SQLSTATE → status).

**Data flow:** raised anywhere in the pipeline → caught in `app.py` →
PgrstResponse → wire.

**Architecture fit:** The single source of truth for the failure contract.
When adding a new failure mode, add the subclass here with the exact PGRST
code + status from `Error/Types.hs` and raise it at the correct rejection
point. Never format error JSON inline in `app.py`.

### 3.11 `app.py` — Composition + lifecycle

**Feature:** Build the FastAPI/Starlette ASGI app with one catch-all route that
runs the pipeline (§1). Bootstrap the pool + schema cache at startup
(`AppState.init` + `schemaCacheLoader` + wait for init). Serve the main +
admin sockets concurrently. Drain the pool + cancel the Listener on shutdown.
Install signal handlers (SIGUSR1 reload schema, SIGUSR2 reload config,
SIGTERM/SIGINT graceful stop).

**Tech:** FastAPI's auto-OpenAPI is disabled (`openapi_url=None`, `docs_url=
None`) because PostgREST serves its own schema-driven OpenAPI at `/`.
Exception handlers are overridden to emit PGRST error JSON, not FastAPI's 422
shape. The catch-all `@app.api_route("/{path:path}", methods=[GET,POST,PATCH,
PUT,DELETE,HEAD,OPTIONS])` exists because PostgREST is schema-driven — paths
come from the DB, not code. `Server-Timing` (jwt/parse/plan/transaction/
response) is computed inline with `time.perf_counter` deltas.

**Data flow:** `Request` → pipeline (§1) → `Response`. Lifecycle:
`AppConfig` → `AppState` → pool + schema cache + Listener task → uvicorn
servers.

**Architecture fit:** The orchestrator. When adding a pipeline stage, thread
it through `catch_all` and keep the rejection-point exception model. When
adding lifecycle behaviour, put it in `_bootstrap` / `_shutdown`, not in
module constructors.

### 3.12 Runtime: `app_state.py`, `listener.py`, `admin.py`, `logger.py`

- **`app_state.py`** — `AppState` dataclass (config, config_path, pool,
  schema_cache, is_listener_on, metrics counters, started_at) + `init` /
  `destroy` / `get_config` / `get_schema_cache`. Free functions take `state`
  first; no methods. Reload swaps `state.conf` / `state.schema_cache` in place.
- **`listener.py`** — asyncpg `LISTEN` on the config channel in a dedicated
  task with exponential backoff (cap 32s). Notification payload → debounced
  `schemaCacheLoader`. Payload semantics: empty / `reload schema` →
  `reload_schema_cache`; `reload config` → re-read config file + DB settings +
  role settings + clear JWT cache if secret changed. Serial processing ensures
  `reload schema` after `reload config` sees the updated config.
- **`admin.py`** — second ASGI socket exposing `/liveness`, `/ready`,
  `/config`, `/reload`, `/schema-cache`, `/metrics` (Prometheus text). `/ready`
  reports schema-cache status + listener-on flag.
- **`logger.py`** — Apache-format access log emitted in `app.py`'s `finally`
  for every response, gated by `should_log_response` (log-level tier + status).
  Observation events (`log_observation`) carry structured reload/legacy
  warnings.

---

## 4. End-to-end data flow: `GET /projects?select=id,name&order=id.desc&limit=2`

Trace one real request through every module to fix the mental model.

1. **`app.py`** receives `GET /projects?select=id,name&order=id.desc&limit=2`.
   Schema cache present → continue.
2. **`auth/`** — no `Authorization` header → `AuthResult{role =
   <db_anon_role>, claims = {}}`.
3. **`apirequest/`** — `user_api_request`: path `["projects"]` + `GET` →
   `Action(kind=READ, mutation=None)` on relation `projects`.
   `query_params.py` parses `select=id,name` → `[SelectItem(Field("id")),
   SelectItem(Field("name"))]`, `order=id.desc` → `[OrderTerm(id, desc)]`,
   `limit=2` → `NonnegRange(0, 2)`. `Preferences` from `Prefer:` (none here).
   `ApiRequest` built.
4. **`plan/`** — `action_plan`: resolves `projects` against the schema cache →
   `Table` with columns `id`, `name`, `client_id`. No embeds. Produces
   `WrappedReadPlan{qi=test.projects, select=[id, name], order=[id desc],
   range=0..2, embeds=[]}`.
5. **`query/`** — `main_query` → `main_read`:
   - `read_builder` → `SELECT "id", "name" FROM "test"."projects" ORDER BY
     "id" DESC LIMIT 2 OFFSET 0` (identifiers escaped; no params).
   - `statements.main_read` wraps it in the source-CTE + outer
     `SELECT …, response_headers, response_status`.
   - `MainQuery{sql, params=[], role=<anon>}`.
6. **`main_tx.py`** — acquires a pool conn, `BEGIN READ ONLY`, applies GUCs
   (`SET LOCAL ROLE`, `search_path`, `method`/`path`/`headers`/…), executes,
   decodes the result row → `ResultSet{table_total=<N>, query_total=2,
   body=<json bytes>, guc_headers=[], guc_status=None}`. Commits (read-only).
7. **`response/`** — `action_response`: media = `application/json` (default
   Accept). Range 0..2 of N: if N>2 → status 206 + `Content-Range: 0-1/*`; if
   N==2 → 200. Headers `Content-Type`, `Content-Range`, `Content-Location`,
   `Content-Length`, `Vary`. Body = the JSON array bytes. `PgrstResponse`
   returned.
8. **`app.py`** wraps in Starlette `Response`, adds `Server-Timing`, emits
   Apache access log in `finally`, returns to wire.

The Haskell oracle (`postgrest-py-oracle` on `:42001`) produces the same
status/headers/body; `scripts/diff.sh /projects` shows `BODY_MATCH` (only
header-name casing differs — py lowercase, hs Pascal — cosmetic).

---

## 5. Development environment

Docker Compose (`compose.yaml`) runs three services on a shared `postgrest-py`
network, all pointed at the same DB + config so responses are comparable:

```
db (postgres:16 + postgis) ── fixtures by ──> db-init (one-shot psql)
   ▲
   ├── postgrest-py  (the port)   :42000 -> 3000
   └── postgrest-hs  (oracle)     :42001 -> 3000
```

Host ports are in the 40000–49999 range to avoid colliding with other host
docker services; internal container ports stay at defaults (5432, 3000).

**Bring the stack up from scratch:**

```sh
docker compose build db postgrest-py        # db image (+postgis), py app image
docker compose up -d db                      # start postgres
docker compose run --rm db-init              # load spec fixtures (one-shot)
docker compose up -d postgrest-py postgrest-hs   # both app servers
```

`db-init` is a one-shot: re-running it against an already-loaded DB corrupts
mid-drop. For a clean reload do `docker compose down -v` then the steps above.

**Verify:**

```sh
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:42000/projects   # 200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:42001/projects   # 200
bash scripts/battery.sh                       # 20/20 MATCH against oracle
bash scripts/diff.sh /projects                # BODY_MATCH
```

**Local (no Docker) dev:** `uv sync` (reads pinned `uv.lock`, main group only)
then `.venv/bin/postgrest` with the `PGRST_*` env vars from `compose.yaml`.
`pytest tests/unit` runs the unit suite (no DB needed). `pytest test/io`
runs the black-box suite — point `POSTGREST_BIN` at `.venv/bin/postgrest`.

---

## 6. Make your first change

A safe first contribution that touches every pipeline stage: **add a new
filter operator** (or extend an existing one). Concretely, pick an operator in
`apirequest/types.py`'s `Operation` enum that isn't fully wired, then:

1. **`apirequest/query_params.py`** — ensure the parser accepts it (most
   operators are already parsed; if not, extend the op-family production).
2. **`apirequest/types.py`** — confirm the ADT carries the operator + operands.
3. **`query/sql_fragment.py`** — add the operator→SQL fragment (escape
   identifiers, value as param with the `$n::text::<coltype>` double-cast).
4. **Verify against the oracle:** pick a fixture row, hit
   `http://localhost:42000/<table>?<col>=<op>.<val>` and
   `http://localhost:42001/...same...`, run `scripts/diff.sh`. `BODY_MATCH` =
   parity.
5. **Add a unit test** under `tests/unit/` (parser + SQL-gen string compare)
   and, if the io suite covers it, an io test.

Conventions to keep:
- Free functions, `state` as first arg — no methods on `AppState`.
- `dataclass`/`Enum` for ADTs; `match`/`isinstance` dispatch; an `assertNever`
  helper for exhaustiveness.
- Identifiers via `escape_ident`; values via `_append_param`. Never `f"{
  value}"` into SQL.
- Cross-reference the Haskell source in every module docstring and in code
  comments (`# port of …`) so differential debugging stays easy.
- One behaviour at a time, gated by the diff battery. No speculative
  abstraction (mirror Haskell module boundaries; don't invent new layers).

---

## 7. Where to read next

- **`PORTING_PLAN.md`** — the phase plan, the Haskell→Python dependency map, the
  proposed layout, and the risk register. Read §3 (target architecture) and §5
  (phased plan) before touching anything cross-cutting.
- **`src/PostgREST/`** — the Haskell reference. When behaviour is ambiguous, the
  Haskell source is the contract; the port follows it while implementing
  Pythonically.
- **Each module's docstring** — every file opens with a port-of header and a
  short “why this exists / how it ports” note. Start there before reading the
  body.
- **`test/io/test_io.py`** — the acceptance gate (black-box). Behaviour parity
  is defined here. Read the test for a feature before implementing the feature.
- **`scripts/diff.sh`, `scripts/battery.sh`** — the differential validation
  loop. Use them constantly.