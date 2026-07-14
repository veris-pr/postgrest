# PostgREST → Python Porting Plan

Port the PostgREST Haskell server (~12,054 LOC, 57 modules in `src/`) to Python,
achieving **functional/behavioral parity** verified against the existing black-box
test suite. Performance parity is explicitly **not** a goal (see §10).

---

## 1. Source architecture (what we're porting)

### 1.1 Entry & request pipeline

```
main/Main.hs → CLI.hs → App.run
                           │
   HTTP req ─→ postgrest (Wai Application)
                           │
   ┌───────────────────────┴───────────────────────┐
   Auth.getAuthResult   (JWT → AuthResult{role, claims})
        │
   ApiRequest.userApiRequest   (parse path, query string, headers, body → ApiRequest)
        │
   Plan.actionPlan             (ApiRequest + SchemaCache → ActionPlan AST)
        │
   Query.mainQuery             (ActionPlan → MainQuery{SQL snippets})
        │
   MainTx.mainTx               (execute via hasql pool → DbResult/ResultSet)
        │
   Response.actionResponse     (DbResult → PgrstResponse{status,headers,body})
        │
   toWaiResponse               (Wai response)
```

Three rejection points (each returns an error without touching the DB):
`ApiRequest` (parse), `Plan` (schema/relationship resolution), `MainTx` (DB/tx).

### 1.2 Module map (size = LOC, the big ones drive the effort)

| Module | LOC | Responsibility |
|---|---|---|
| `SchemaCache.hs` | 1228 | Query PG system catalogs → schema cache (tables, rels, routines, representations, media handlers, timezones) |
| `Plan.hs` | 1162 | Build AST: read/mutate/call/inspect plans, resource-embedding tree, coercion resolution |
| `ApiRequest/QueryParams.hs` | 864 | Parse PostgREST query-string DSL (`select`, `filter`, `order`, `range`, `embed`, `or/and/not`, json ops, aggregates) |
| `Config.hs` | 805 | Config from env + `.conf` file + in-DB `db-config`; proxy, JSPath, isolation levels |
| `Error.hs` | 713 | `Error` ADT → HTTP response (PGRST error codes, JSON shape, status, headers) |
| `Query/SqlFragment.hs` | 712 | Composable SQL fragments + **identifier escaping** (security-critical) |
| `Response/OpenAPI.hs` | 454 | OpenAPI/Swagger generation |
| `AppState.hs` | 432 | Runtime state: pool, schema cache, config, JWT cache, pg version, SCacheStatus, debounced loader |
| `App.hs` | 337 | Compose pipeline; Wai app; sockets; signal handlers; server-timing |
| `Response.hs` | 302 | DbResult → HTTP (headers, content-range, content-location, prefer-applied, GUC headers/status) |
| `ApiRequest/Preferences.hs` | 291 | `Prefer:` header parsing (count, resolution, representation, handling, tx, max-affected) |
| `Query/QueryBuilder.hs` | 284 | ReadPlanTree/MutatePlan → SQL (resource embedding = recursive JSON aggregation) |
| `ApiRequest/Types.hs` | 279 | ADTs: Mutation, Action, LogicTree, OpExpr, OrderTerm, SelectItem, Filter, Payload… |
| `MainTx.hs` | 273 | Transaction orchestration, isolation, rollback, result decoding, fail checks |
| `Logger.hs` | 259 | Apache-format logging |
| `Cache/Sieve.hs` | 218 | ETag / cache-control from query plan |
| `MediaType.hs` | 209 | Media type enum + RFC content negotiation |
| `Config/Database.hs` | 207 | DB-side config + pg version + role settings queries |
| `ApiRequest.hs` | 197 | Top-level ApiRequest construction from Wai request |
| `SchemaCache/Routine.hs` | 147 | Function/routine metadata, media handlers |
| `CLI.hs` | 144 | optparse-applicative CLI (run/dump-config/dump-schema/ready) |
| `Error/Types.hs` | 138 | Error ADT definitions (PGRST1XX/2XX/3XX, PgError) |
| `ApiRequest/Payload.hs` | 138 | Request body → Payload (JSON/CSV/form) |
| `Auth/Jwt.hs` | 125 | JWT decode/verify (HS/RS, JWK set, claims) |
| `Metrics.hs` | 124 | Prometheus metrics |
| `Plan/Types.hs` | 123 | CoercibleField/LogicTree/Filter/OrderTerm (post-resolution AST) |
| `RangeQuery.hs` | 121 | Range header → limit/offset; content-range computation |
| `Query/Statements.hs` | 121 | Assemble final SQL statements (mainRead/mainWrite/mainCall) |
| `Listener.hs` | 118 | LISTEN/NOTIFY reload, exponential backoff |
| `Auth/JwtCache.hs` | 115 | Concurrent JWT cache (STM-hamt) |
| (30 smaller modules) | ~1900 | Plan/CallPlan, MutatePlan, ReadPlan, Negotiate, SchemaCache/{Table,Relationship,Identifiers,Representations}, Auth/Types, Config/{Proxy,JSPath,PgVersion}, Response/{Performance,GucHeader}, Query/PreQuery, Admin, Observation, Metrics, Cors, Unix, Network, Debounce, TimeIt, Version, Client… |

### 1.3 Runtime concerns beyond the request path

- **AppState** holds mutable shared state (config that can reload, schema cache that
  can reload, JWT cache, pg version). Haskell uses `IORef` + `TMVar` + `STM-hamt`.
- **Listener** runs a dedicated LISTEN/NOTIFY connection in a forked thread with
  exponential backoff; notifications trigger `schemaCacheLoader` (debounced).
- **Admin server** is a second HTTP socket exposing `/liveness`, `/ready`,
  `/config`, `/reload`, `/schema-cache`, Prometheus metrics.
- **Connection worker** retries the pool with backoff; `Retry-After` hint on 503.
- **Signals** (Unix) trigger config/schema reload and graceful shutdown.

### 1.4 Tests (the acceptance gate)

| Suite | Lang | LOC | Role in port |
|---|---|---|---|
| `test/io/` | Python | ~2954 | **Black-box**: launches `POSTGREST_BIN` as subprocess, hits HTTP. Reusable **verbatim** against the Python binary — primary acceptance gate. |
| `test/spec/` | Haskell | ~14,000 (12,209 in Query alone) | Unit/property tests of SQL gen & parsing. **Port to pytest** as unit tests. |
| `test/doc/`,`load/`,`memory/`,`observability/`,`pgbench/` | mixed | — | Auxiliary; port select ones later. |

**Key insight:** `test/io/config.py` resolves `POSTGREST_BIN = shutil.which("postgrest")`.
A Python package exposing a `postgrest` console script makes the entire io suite
run against the port with zero changes — just point `POSTGREST_BIN` at it.

---

## 2. Haskell → Python dependency mapping

| Haskell dep | Purpose | Python choice | Notes |
|---|---|---|---|
| `hasql`, `hasql-pool`, `hasql-transaction`, `hasql-notifications` | PG driver, pool, tx, LISTEN | **asyncpg** + `asyncpg.create_pool` | Native LISTEN/NOTIFY, prepared-stmt cache, fastest. No sync API → port is async-first. |
| `warp`, `wai`, `wai-cors`, `wai-extra`, `wai-logger` | HTTP server + middleware | **FastAPI** (on Starlette) + **Uvicorn** + `fastapi.middleware` | FastAPI = Starlette + DI + Pydantic; `CORSMiddleware` reused. See §3.4 for fit + gotchas. |
| (config + internal models) | typed config + ADTs | **Pydantic v2** + **pydantic-settings** | `AppConfig` via `BaseSettings`; internal ADTs as `BaseModel`/`Enum`. |
| `aeson`, `aeson-jsonpath`, `scientific`, `vector` | JSON, JSONPath, numbers | stdlib `json` (+ `orjson`), `jsonpath-ng` | Preserve numeric precision (Decimal where needed). |
| `jose-jwt`, `crypton` | JWT + crypto | **PyJWT** + **cryptography** | HS/RS/ES, JWK set, kid. |
| `optparse-applicative` | CLI | **argparse** (or `click`) | Match subcommands: run/dump-config/dump-schema/ready. |
| `configurator-pg` | `.conf` parser + env | **pydantic-settings** (env/validation) + **custom small `.conf` parser** | `BaseSettings` handles env+types+defaults; custom parser keeps `.conf` syntax (see §9). |
| `http-types` | status/headers | `starlette`/`fastapi`/`httpx` | |
| `prometheus-client`, `prometheus-metrics-ghc` | metrics | **prometheus-client** | |
| `swagger2` | OpenAPI | **manual JSON gen** | Static-ish; generate dict → json. |
| `cassava` | CSV | stdlib `csv` (+ streaming) | |
| `regex-tdfa` | regex | stdlib `re` | |
| `fuzzyset` | fuzzy table match | **rapidfuzz** (or `thefuzz`) | For "did you mean" table hints. |
| `network`, `network-uri` | sockets/URIs | stdlib | |
| `stm`, `stm-hamt`, `focus`, `some` | concurrent state | **asyncio** primitives (Lock, Event, Queue) + plain dict | GIL + single-loop async; see §8. |
| `auto-update`, `fast-logger` | logging | stdlib `logging` + custom formatter | Apache format. |
| `retry` | backoff | custom or `tenacity` | |
| `neat-interpolation` | multiline SQL strings | triple-quoted strings | |
| `protolude`, `lens`, `lens-aeson`, `mtl`, `either`, `extra` | prelude/lens/monads | idiomatic Python (no lens lib) | Replace lens with explicit accessors. |
| `insert-ordered-containers` | insertion-ordered hashmap | `dict` (3.7+ ordered) | |
| `cookie`, `base64-bytestring`, `case-insensitive`, `uuid`, `time` | misc | stdlib + `http.cookies` | |
| `postgresql-libpq` | low-level PQ | via asyncpg | |

---

## 3. Target Python architecture

### 3.1 Principles

- **Async-first**: one `asyncio` event loop. DB, HTTP, LISTEN all async.
- **Behavior parity**: identical HTTP semantics, PGRST error codes/JSON, config
  format, env vars (`PGRST_*`), CLI flags — **drop-in replacement**.
- **Security parity**: no SQL string interpolation for values; parameterized
  queries only; rigorous identifier escaping (reimplement `escapeIdent`).
- **Incremental**: each phase ends with a buildable, testable slice.
- **No speculative abstraction** (YAGNI): mirror Haskell module boundaries;
  don't invent new layers.
- **Functions over classes; mirror Haskell.** Prefer free functions over OOP
  classes; mirror module/function names; pass state explicitly as a parameter
  (e.g. `app_state.get_config(state)`), mirroring Haskell's
  `AppState.getConfig appState`. Pydantic/dataclass records for Haskell `data`
  ADTs are fine (that's data translation, not OOP). Minimize divergence to make
  differential debugging against the Haskell source straightforward.

### 3.2 Proposed package layout

```
postgrest_py/                 # Python package (name TBD, see §9)
├── __main__.py               # entry: set buffering, call cli.main()
├── cli.py                    # CLI.hs            — argparse, subcommands
├── app.py                    # App.hs            — ASGI app, pipeline compose
├── app_state.py              # AppState.hs       — runtime state + loaders
├── config/
│   ├── __init__.py           # Config.hs         — AppConfig dataclass + readAppConfig
│   ├── database.py           # Config/Database.hs
│   ├── proxy.py              # Config/Proxy.hs
│   ├── jspath.py             # Config/JSPath.hs
│   └── pg_version.py         # Config/PgVersion.hs
├── apirequest/
│   ├── __init__.py           # ApiRequest.hs     — userApiRequest
│   ├── types.py              # ApiRequest/Types.hs
│   ├── query_params.py       # ApiRequest/QueryParams.hs  (biggest parser)
│   ├── preferences.py        # ApiRequest/Preferences.hs
│   └── payload.py            # ApiRequest/Payload.hs
├── plan/
│   ├── __init__.py           # Plan.hs           — actionPlan
│   ├── types.py              # Plan/Types.hs
│   ├── read_plan.py          # Plan/ReadPlan.hs
│   ├── mutate_plan.py        # Plan/MutatePlan.hs
│   ├── call_plan.py          # Plan/CallPlan.hs
│   └── negotiate.py          # Plan/Negotiate.hs
├── query/
│   ├── __init__.py           # Query.hs          — mainQuery
│   ├── query_builder.py      # Query/QueryBuilder.hs
│   ├── sql_fragment.py       # Query/SqlFragment.hs   (security-critical)
│   ├── statements.py         # Query/Statements.hs
│   └── pre_query.py          # Query/PreQuery.hs
├── schemacache/
│   ├── __init__.py           # SchemaCache.hs    (biggest module)
│   ├── identifiers.py        # SchemaCache/Identifiers.hs
│   ├── table.py              # SchemaCache/Table.hs
│   ├── relationship.py       # SchemaCache/Relationship.hs
│   ├── routine.py            # SchemaCache/Routine.hs
│   └── representations.py    # SchemaCache/Representations.hs
├── auth/
│   ├── __init__.py           # Auth.hs
│   ├── jwt.py                # Auth/Jwt.hs
│   ├── jwt_cache.py          # Auth/JwtCache.hs
│   └── types.py              # Auth/Types.hs
├── response/
│   ├── __init__.py           # Response.hs
│   ├── openapi.py            # Response/OpenAPI.hs
│   ├── performance.py        # Response/Performance.hs
│   └── guc_header.py         # Response/GucHeader.hs
├── error/
│   ├── __init__.py           # Error.hs          — errorResponseFor
│   └── types.py              # Error/Types.hs
├── main_tx.py                # MainTx.hs         — tx orchestration + decode
├── media_type.py             # MediaType.hs
├── range_query.py            # RangeQuery.hs
├── cache_sieve.py            # Cache/Sieve.hs
├── admin.py                  # Admin.hs
├── listener.py               # Listener.hs
├── logger.py                 # Logger.hs + Logger/Apache.hs
├── metrics.py                # Metrics.hs
├── observation.py            # Observation.hs
├── cors.py                   # Cors.hs
├── network.py                # Network.hs
├── unix.py                   # Unix.hs (signals; unix socket)
├── debounce.py               # Debounce.hs
├── time_it.py                # TimeIt.hs
├── version.py                # Version.hs
├── client.py                 # Client.hs         — admin HTTP client (ready cmd)
└── db.py                     # asyncpg pool/tx wrapper (hasql facade)
```

Console script: `postgrest = postgrest_py.__main__:main` so `POSTGREST_BIN=postgrest` works.

### 3.3 Haskell constructs → Python idioms

| Haskell | Python |
|---|---|
| `data` ADT with constructors | **Pydantic `BaseModel`** / `Enum`; `match` (3.10+) or `isinstance` dispatch |
| `Either Error a` / `ExceptT` | raise `PostgrestError` subclasses; `async def` functions |
| `Maybe a` | `Optional[a]`, `None` |
| `WriterT` (auth role capture) | return tuple or context var |
| `IORef` (mutable ref) | plain attribute (single-loop async; guard with `asyncio.Lock` if reloaded concurrently) |
| `TMVar` / `STM` | `asyncio.Event` / `asyncio.Lock` / `asyncio.Queue` |
| `STM-hamt` (JWT cache) | `dict` + `asyncio.Lock` (or `cachetools.TTLCache`) |
| Laziness / memoized fuzzy index | `functools.lru_cache` / lazy property |
| `Tree ReadPlan` (recursive) | recursive dataclass / `list[Node]` children |
| `Snippet` (SQL text + params) | `Snippet` class: `.sql` str with `$n` + `.params` list — **never `str.format` values** |
| `ByteString`/`LBS` | `bytes` / response bodies as bytes |
| `Wai.Application` | **FastAPI** app (Starlette ASGI under the hood) |
| `Warp.runSettings` | `uvicorn.Server(uvicorn.Config(app, ...))` (FastAPI is ASGI) |
| Lenses (`^?`, `key`, `_Integral`) | explicit helper functions / `jsonpath_ng` |

### 3.4 Framework fit — FastAPI + Pydantic

FastAPI sits on Starlette + Uvicorn, so no server-side capability is lost.
Pydantic v2 (Rust core) for config + internal ADTs.

**Strong fits:**
- **`AppConfig`** → `pydantic-settings.BaseSettings`: env loading, type coercion,
  validation, defaults, nested models — direct replacement for much of the
  805-LOC `Config.hs` boilerplate. `.conf` file still needs a small custom parser
  that feeds `BaseSettings` (custom settings source).
- **Internal ADTs** (`ApiRequest`, `SchemaCache` types, `Plan` AST, `AuthResult`,
  `ResultSet`, PGRST `Error` hierarchy) → `BaseModel` + `Enum` + discriminated
  unions. Validation + JSON (de)serialization for the many Haskell ADTs.
- **CORS** → `fastapi.middleware.cors.CORSMiddleware` (same Starlette middleware).

**Neutral / mechanical:**
- **Routing:** PostgREST is one dynamic catch-all — `@app.api_route("/{path:path}",
  methods=[GET,POST,PATCH,PUT,DELETE,HEAD,OPTIONS])`. Path parsed manually into
  schema/table/pk/embed (same as Haskell `ApiRequest`). FastAPI's typed-route
  value prop doesn't apply, but catch-all works fine.
- **Responses:** use `Response`/`JSONResponse`/`StreamingResponse` directly with
  explicit status + headers (206/416/201/204/GUC-driven). No static response model.

**Gotchas requiring explicit handling:**
- **OpenAPI conflict (important):** FastAPI auto-generates `/openapi.json` +
  `/docs` from declared routes. PostgREST must serve its **own** manually-generated
  OpenAPI (from `schemacache`, 454-LOC `Response/OpenAPI.hs`) at the API root.
  → Disable FastAPI's auto OpenAPI (`openapi_url=None`, `docs_url=None`,
  `redoc_url=None`) and mount the PostgREST-generated spec at the correct path.
  Never let FastAPI's generator run — it can't see DB-schema-defined resources.
- **Default error handlers:** FastAPI's `RequestValidationError` → 422 JSON shape
  differs from PostgREST's PGRST error format. → Override exception handlers
  (`@app.exception_handler`) to emit PGRST error JSON; `error/` module owns shape.
- **Pydantic validation on hot path:** every request builds `ApiRequest` + `Plan`
  nodes. Tune `model_config`; use `model_construct` for internally-trusted models
  to skip re-validation. DB I/O dominates latency anyway.
- **ASGI lifespan:** use FastAPI `lifespan` context manager to init/drain pool,
  start Listener task, load schema cache — mirrors Haskell `bracket`/`finally`
  in `App.run`.

---

## 4. Porting principles & guardrails

1. **One module at a time, one behavior at a time.** Mirror Haskell file → Python
   file; keep function names translatable so cross-referencing is easy.
2. **Security first.** `sql_fragment.py` (identifier escaping, value params) gets
   extra review + property tests before anything touches a real DB.
3. **Test-gated phases.** A phase is done only when its designated io/spec tests pass.
4. **No behavior drift.** When in doubt, match Haskell output byte-for-byte
   (headers, status, body, error JSON). The io snapshot tests enforce this.
5. **Keep Haskell `src/` in-tree** as the reference until the port is complete; do
   not delete it mid-port.

---

## 5. Phased implementation plan

Each phase: **goal → deliverables → verifiable milestone**. Phases are ordered so
each is independently buildable and testable.

### Phase 0 — Skeleton + vertical slice ⭐ (proves the whole pipeline)
**Goal:** `GET /projects` returns a JSON array; one io test passes end-to-end.
- Package layout, `pyproject.toml`, `postgrest` console script.
- `cli.py`: `run` subcommand (argparse) reading minimal env (`PGRST_DB_URI`/`PG*`,
  `PGRST_DB_SCHEMAS`, `PGRST_DB_ANON_ROLE`, `PGRST_SERVER_PORT`).
- `config/`: minimal `AppConfig` (enough to run).
- `db.py`: asyncpg pool wrapper.
- `schemacache/`: minimal — tables only (name, schema, columns, pk).
- `apirequest/`: minimal — path → `ActRelationRead`, no query params.
- `plan/`: minimal `WrappedReadPlan` (select *, no embed).
- `query/`: `SELECT * FROM <schema>.<table> LIMIT n OFFSET m` parameterized.
- `main_tx.py`: execute + decode rows.
- `response/`: JSON array + `Content-Range` + status 200/206.
- `app.py`: ASGI app on uvicorn; anon role (no JWT).
- **Milestone:** `test/io/test_sanity.py::test_plain_get` + `test_port_connection` pass.

### Phase 1 — Config full
**Goal:** full config parity; `dump-config` byte-exact.
- All `AppConfig` fields; `.conf` parser (same syntax); env override (`PGRST_*`);
  in-DB config (`db-config`); role isolation levels; proxy URI; JSPath; secret
  parsing; connection settings assembly; `addFallbackAppName`/`addTargetSessionAttrs`.
- `dump-config`, `dump-schema` subcommands.
- **Milestone:** `test/io/test_cli.py` config/dump tests pass; `test_io.py` config reload tests.

### Phase 2 — ApiRequest full
**Goal:** parse the full PostgREST query DSL.
- `query_params.py`: `select` (with aliases, casts, json paths, aggregates, spreads),
  filters (`eq,neq,gt,...,in,notin,is,isnot,like,ilike,cs,cd,ov,sl,adj,fts,plfts,phfts,wfts`),
  `and`/`or`/`not` logic trees, `order` (with nulls, rel order), `range`, `embed`
  (`&select=...!order(...)!limit(...)`, spread `...`, `!inner`, `!hint`), `on_conflict`.
- `preferences.py`: all `Prefer:` directives.
- `payload.py`: JSON / CSV / `text/plain` / `application/x-www-form-urlencoded`.
- `media_type.py`: full media-type enum + Accept negotiation.
- `range_query.py`: Range header parse + content-range compute.
- **Milestone:** ported `test/spec/Feature/Query/*` unit tests pass (parser-only, no DB).

### Phase 3 — SchemaCache full
**Goal:** complete schema introspection.
- All system-catalog queries (tables/views, columns, PKs, FKs, relationships,
  junctions, computed relationships, routines/params, representations, media
  handlers, timezones, pg version).
- Relationships map + fuzzy index (rapidfuzz) for "did you mean".
- `querySchemaCache`, `showSummary`, `decodeFuncs`.
- **Milestone:** `dump-schema` output matches Haskell; `test/io` schema-cache reload + big-schema tests pass.

### Phase 4 — Plan full
**Goal:** full AST building incl. resource embedding.
- `read_plan`/`mutate_plan`/`call_plan`; embedding tree from relationships;
  coercion resolution (`CoercibleField` + data representations); content
  negotiation (`negotiate.py`); legacy-target-name warnings.
- **Milestone:** ported spec tests for plan/embedding pass.

### Phase 5 — Query / SQL generation full ⚠️ (security-critical core)
**Goal:** generate correct, injection-safe SQL for all actions.
- `sql_fragment.py`: identifier escaping (`escapeIdent`, `quoteQi`), all fragments
  (joins, where, order, group, limit/offset, json aggregation, location, GUC
  headers/status, source CTE). **Property tests for escaping.**
- `query_builder.py`: recursive read/mutate/call/count query assembly.
- `statements.py`: final statement assembly (WITH … SELECT …).
- `pre_query.py`: tx vars (role, search_path, etc.) + pre-request fn.
- `Snippet` abstraction: `.sql` + `.params`, merged compositionally.
- **Milestone:** ported `test/spec/Feature/Query/*` SQL-generation tests pass (string comparison of generated SQL or executed results).

### Phase 6 — MainTx + execution full
**Goal:** correct transaction orchestration + result decoding.
- `main_tx.py`: tx modes (read/write), isolation levels, rollback prefs,
  `optionalRollback`, fail checks (`failNotSingular`, `failPut`,
  `failExceedsMaxAffectedPref`), `condemn` on failure.
- `ResultSet` decoding (total, page_total, location, body, GUC headers/status,
  inserted); EXPLAIN for estimated count; planned count optimization.
- Prepared-statement usage (asyncpg cache).
- **Milestone:** io tests for transactions, rollback, singularity, upsert, max-affected pass.

### Phase 7 — Response full
**Goal:** full HTTP response semantics + all media types + errors.
- All media types: `application/json`, vendored singular/array JSON (+strip),
  `text/csv`, `text/plain`, `application/openapi+json`, vendored `plan` formats.
- Headers: `Content-Range`, `Content-Location`, `Content-Length`,
  `Prefer-Applied`, `Location`, `Content-Type`, `Vary`, GUC-driven headers/status,
  `Server-Timing`, `Retry-After`, `Warning`, ETag/`Cache-Control` (Sieve).
- `error/`: full PGRST error code table + JSON shape + status mapping +
  client-error-verbosity.
- `openapi.py`: full OpenAPI generation.
- **Milestone:** io tests for output formats, headers, errors, OpenAPI, ETag pass.

### Phase 8 — Auth full
**Goal:** JWT auth parity.
- `jwt.py`: HS256/384/512, RS256/384/512, ES*, JWK set + `kid`, secret-from-DB,
  claim validation (`exp`, `nbf`, `iat`, `aud`, `role`, `aalg`).
- `jwt_cache.py`: TTL cache keyed by token (asyncio + dict/LRU).
- `auth/__init__.py`: `getAuthResult` → role/claims; `set role` via tx vars.
- **Milestone:** `test/io/test_auth.py` + ported `test/spec/Feature/Auth/*` pass.

### Phase 9 — App + HTTP full
**Goal:** production HTTP behavior.
- CORS middleware (`cors.py`); trace-header middleware; `Vary` header;
  server-timing; `Retry-After` 503 hint; connection-worker launch on stale cache;
  unix socket bind; signal handlers (reload config, reload schema, graceful stop);
  graceful pool drain on shutdown.
- **Milestone:** io tests for CORS, unix socket, signals, headers, observability pass.

### Phase 10 — Listener (LISTEN/NOTIFY reload)
**Goal:** auto-reload on DB notify.
- `listener.py`: asyncpg LISTEN on `configDbChannel`; notification → debounced
  `schemaCacheLoader`; exponential backoff (cap 32s); `isListenerOn` state;
  db-listener-bug workaround; `killApp` on non-recovery.
- **Milestone:** `test/io` listener + reload tests pass.

### Phase 11 — Admin server + observability
**Goal:** admin endpoints + logging + metrics.
- `admin.py`: separate ASGI app on admin socket — `/liveness`, `/ready`,
  `/config`, `/reload`, `/schema-cache`, `/metrics` (Prometheus).
- `logger.py` + Apache format; `metrics.py` (DB pool, schema cache, JIT, tx counts).
- `observation.py`: observation event bus → log/metrics.
- **Milestone:** `test/io` admin + observability tests pass; `test/observability/` ported.

### Phase 12 — Hardening, perf, polish
**Goal:** release-ready.
- Prepared-statement tuning (asyncpg `statement_cache_size`); pool sizing/recovery;
  pg-version gate (`minimumPgVersion`); streaming responses for large bodies
  (asyncpg cursor + ASGI streaming); big-schema perf; memory;
  full `test/io` green; port remaining spec tests; docs sync.
- **Milestone:** entire `test/io` suite + `test/load`, `test/memory` pass.

---

## 6. Test strategy

0. **Differential testing against the Haskell binary (primary gate).** Build
   the Haskell `postgrest` from this checkout as the reference oracle; run the
   io suite against both binaries (`POSTGREST_BIN=<haskell>` vs
   `POSTGREST_BIN=<python>`) and diff HTTP responses (status / headers / body).
   Every increment is validated this way before moving on. Requires a running
   PostgreSQL loaded with `test/spec/fixtures/load.sql` (or `test/io/fixtures/`).
1. **Acceptance = `test/io/` verbatim.** Point `POSTGREST_BIN` at the Python
   `postgrest` script; run `pytest test/io`. This is the merge gate.
2. **Unit = ported `test/spec/`.** Translate Haskell spec tests to pytest,
   grouped by feature (`tests/unit/feature/query/`, `…/auth/`, `…/openapi/`).
   These run without a server (pure function tests for parsing/SQL-gen).
3. **Property tests** for `sql_fragment` escaping (fuzz identifiers/values →
   assert no injection, round-trip equality).
4. **CI matrix**: PostgreSQL 13–17 (match upstream supported versions) + Python 3.11/3.12/3.13.
5. **Coverage gate**: target ≥90% on `query/`, `plan/`, `error/`, `sql_fragment`.

---

## 7. Effort estimate (rough, caveat-heavy)

Faithful port of a 12k-LOC Haskell codebase with deep PG semantics. Order of
magnitude for one experienced engineer:

| Phase | Effort | Notes |
|---|---|---|
| 0 Skeleton+slice | 3–5 days | proves pipeline |
| 1 Config | 4–6 days | many options + in-DB config |
| 2 ApiRequest | 7–10 days | biggest parser (864 LOC DSL) |
| 3 SchemaCache | 7–10 days | biggest module (1228 LOC, system catalogs) |
| 4 Plan | 7–10 days | embedding tree + coercion (1162 LOC) |
| 5 Query/SQL | 7–10 days | security-critical; 700+284+121 LOC |
| 6 MainTx | 4–6 days | tx + decoding |
| 7 Response | 6–8 days | media types + OpenAPI + errors |
| 8 Auth | 4–6 days | JWT + cache |
| 9 App/HTTP | 4–6 days | middleware + signals + sockets |
| 10 Listener | 2–3 days | |
| 11 Admin+obs | 3–5 days | |
| 12 Hardening | 7–14 days | perf + full test pass + edge cases |

**Total: ~10–16 engineer-weeks** for functional parity. A small team (2–3) can
parallelize after Phase 0 (independent phases: Config/Auth/Admin/Listener vs the
parser/plan/query core). These are planning numbers, not commitments.

---

## 8. Risk register (Haskell-specific)

| Risk | Impact | Mitigation |
|---|---|---|
| **SQL injection** via bad escaping | Critical | `Snippet` abstraction (sql+params); reimplement `escapeIdent` exactly; property tests; security review of `sql_fragment.py` before DB use. |
| **Concurrency model mismatch** (STM → asyncio) | High | Single event loop; `AppState` fields are plain attrs swapped in-loop; `asyncio.Lock`/`Event` for reload coordination; LISTEN in own task. No threads needed except maybe signal handler thread. |
| **Prepared-statement cache parity** (hasql reuses) | Medium | asyncpg auto prepared-stmt cache; verify `statement_cache_size`; watch for `prepared statement does not exist` across reconnects. |
| **Numeric precision** (aeson Scientific vs float) | Medium | Use `Decimal` where Haskell used Scientific; json decode with `parse_float=Decimal`. |
| **Lazy evaluation** (memoized fuzzy index, cheap throwaway) | Low | Explicit `lru_cache` / lazy properties; no behavior change. |
| **ADT exhaustiveness** (GHC warns on non-exhaustive) | Medium | `match` statements + `assertNever` helper; unit tests per constructor. |
| **Resource embedding SQL complexity** (recursive JSON agg) | High | Port `QueryBuilder`/`SqlFragment` mechanically; verify against spec Query tests (12k LOC) — they cover embedding exhaustively. |
| **Streaming large responses** | Medium | ASGI streaming + asyncpg cursor for big result sets; test with `test/load`. |
| **Error code/JSON byte parity** | Medium | Port `Error/Types.hs` + `Error.hs` verbatim; io error tests enforce shape. |
| **HTTP edge cases** (206/416/HEAD/content-range) | Medium | Starlette low-level responses; match `http-types` semantics; io tests enforce. |
| **`configurator-pg` .conf syntax** quirks | Low | Implement small parser matching upstream grammar; test against `test/io/configs/`. |
| **Performance vs Haskell** | Expected | Out of scope for parity; document expected throughput delta; asyncpg+uvicorn is best-in-class Python. |
| **FastAPI auto-OpenAPI / default errors** | Medium | Disable `openapi_url`/`docs_url`; mount PostgREST's own OpenAPI. Override exception handlers → PGRST error JSON. See §3.4. |

---

## 9. Decisions requiring your input ⚠️

These shape the whole port. Please confirm before Phase 0 starts.

1. **Async-first (asyncio)?** Recommended yes — asyncpg/uvicorn/starlette are all
   async; Haskell's lightweight-thread model maps cleanly. Alternative: sync
   (psycopg3) + threaded server — worse fit, more locking headaches.
2. **DB driver: `asyncpg` (recommended) vs `psycopg` v3?** asyncpg = fastest,
   native LISTEN/NOTIFY, prepared-stmt cache. FastAPI is async-native → fits.
3. **HTTP stack: FastAPI + Pydantic + Uvicorn** ✅ (your choice — confirmed).
   See §3.4 for fit + gotchas (OpenAPI conflict, error-handler override).
4. **v1 scope: full functional parity (recommended, phased) vs MVP subset?**
   MVP could be read-only + JSON + JWT (skip embedding/OpenAPI/CSV/listener/admin).
   Recommend full parity, delivered phase-by-phase.
5. **Package name + binary name.** Recommend package `postgrest_py`, console
   script `postgrest` (so `POSTGREST_BIN=postgrest` reuses io tests). Confirm
   name, or pick another (e.g. `pypostgrest`, `postgrest-py`).
6. **Drop-in config/CLI compat?** Keep identical `.conf` syntax, `PGRST_*` env
   vars, and CLI flags so users can swap the binary with no config changes?
   Recommended yes.
7. **Target Python version: 3.11+ (recommended)?** Needs `match`, `TaskGroup`,
   exception groups, `Self` type. 3.10 minimum; 3.11+ preferred.
8. **Performance goal: functional parity only, perf best-effort?** Recommended.
   Python will be slower than Haskell `-O2`. Confirm acceptable.
9. **License: keep upstream BSD?** Recommended yes.
10. **Repo layout on this `postgrest-py` branch:** add `postgrest_py/` package
    alongside Haskell `src/` (keep Haskell as reference until port complete)?
    Recommended yes.

---

## 10. Non-goals (explicit)

- Matching Haskell `-O2` throughput/latency.
- Re-implementing GHC RTS features (no green-thread scheduler; asyncio only).
- Re-implementing `warp`'s zero-copy I/O.
- Changing the API surface, config format, or error contract.
- Replacing the Haskell project upstream.