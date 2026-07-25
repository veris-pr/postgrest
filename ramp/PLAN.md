# PLAN

Thirteen phases, ordered most-concrete-and-verifiable first. One phase in flight
at a time. Never advance on a red exit criterion.

Read [`README.md`](README.md) first for the doctrine this plan assumes, and
[`PREREQUISITES.md`](PREREQUISITES.md) for the entry gate.

---

## 1. The working method

Every phase runs the same five-step loop. Steps 4 and 5 are the ones people skip,
and skipping them is what turns a rebuild into a pile of code that passes tests
nobody understands.

```
  ┌─ 1. PREDICT ─────────────────────────────────────────────────┐
  │  Before reading the source: write down what you expect it    │
  │  to do. In the corpus case file, in the `predicted:` field.  │
  └──────────────────────────────┬───────────────────────────────┘
                                 ▼
  ┌─ 2. READ ────────────────────────────────────────────────────┐
  │  The source files named in the phase's Read list. Log every  │
  │  question that costs you real effort — that log becomes the  │
  │  explanation docs.                                           │
  └──────────────────────────────┬───────────────────────────────┘
                                 ▼
  ┌─ 3. PORT ────────────────────────────────────────────────────┐
  │  The concept, not the syntax. Stated analogs in §2. Commit   │
  │  per TODO item, test in the same commit as the code.         │
  └──────────────────────────────┬───────────────────────────────┘
                                 ▼
  ┌─ 4. VERIFY DIFFERENTIALLY ───────────────────────────────────┐
  │  probe run. Real binary versus yours. A divergence is a      │
  │  finding, not a failure — follow the protocol in HOWTO.md.   │
  └──────────────────────────────┬───────────────────────────────┘
                                 ▼
  ┌─ 5. RE-READ AND RECORD THE GAP ──────────────────────────────┐
  │  Go back to the source with the port working. Write down     │
  │  what upstream does that you did not port, in the module's   │
  │  `In PostgREST` doc sections. This is the phase deliverable  │
  │  that makes the difference between porting and understanding.│
  └──────────────────────────────────────────────────────────────┘
```

**Phase done** = every exit criterion mechanically green **and** every doc in the
module's [`docs/<module>/README.md`](docs/README.md) index off `planned`.

Where step 1 feels artificial, do it anyway. A written-down wrong prediction is
the single highest-value artifact this project produces: it marks precisely where
your model of the system was wrong, which is information you cannot get any other
way and will not remember without writing it down.

---

## 2. Conventions and standing decisions

### Naming

Mirror upstream, translated to Python conventions, so that any file in
[`pyrest/`](pyrest/) can be traced back by name alone:

| Upstream | Here |
|---|---|
| `PostgREST.ApiRequest.QueryParams` | `pyrest/apirequest/query_params.py` |
| `userApiRequest` | `user_api_request` |
| `data ActionPlan = Db … \| NoDb …` | `ActionPlan = Db \| NoDb` (frozen dataclasses, union alias) |
| `mqTxVars`, `mqMain` | `MainQuery.tx_vars`, `MainQuery.main` |

Record prefixes (`mq`, `iu`, `configX`) exist in Haskell because record fields
share a namespace. Drop them; keep the stem.

### Stated analogs

Decided once, here, so they are never re-litigated per module:

| Upstream mechanism | Analog | Rationale |
|---|---|---|
| `IORef`, `TMVar`, `stm-hamt` | one `AppState` object on one event loop; `asyncio.Lock` only where an invariant genuinely spans an await | The GIL plus a single loop removes most of what STM is for. Reaching for locks everywhere ports the anxiety, not the design. |
| `ExceptT Error IO` | a mirrored exception hierarchy, caught in `app.py` at the point [`App.hs:159`](../src/PostgREST/App.hs) runs `runExceptT` | Short-circuiting with a typed error at one boundary is what both are doing. |
| `Either`-returning pure functions | return value on success, raise on failure — **except** in parsers, which return an error value so multiple errors can be collected | Matches where upstream itself distinguishes. |
| algebraic data types | frozen dataclasses in a `type X = A \| B` union, consumed with `match` | Exhaustiveness is checked by mypy rather than the compiler; accept the weaker guarantee. |
| `Snippet` (parameterised SQL) | a `Fragment` dataclass of `(text, params)` | **Never f-strings for SQL.** See §6. |
| `hasql` pool and sessions | `asyncpg` pool; one connection per request transaction | |
| lens, `Protolude`, `mtl` | explicit accessors, the standard library | Nothing is gained by simulating them. |
| `warp` + `wai` middleware | `uvicorn` + Starlette ASGI middleware | |
| Haskell laziness | nothing — evaluate eagerly | Where upstream's laziness is load-bearing (streaming large bodies), that is noted as a gap rather than emulated. |

### Errors mirror upstream's hierarchy

`pyrest/error/types.py` mirrors [`Error/Types.hs`](../src/PostgREST/Error/Types.hs)
class for class, so a divergence can be reported as *"expected `ApiRequestError`
subclass, got `SchemaCacheError`"* rather than as a string mismatch. Compare on
class, then on PGRST code, then on message. Message text is the least significant
comparison and the most likely to churn.

### Bar for code

- `ruff check` and `mypy --strict` clean. Stubs typecheck even while unimplemented.
- Every code commit carries its test. No "tests to follow".
- Async everywhere below `app.py`. `asyncpg` has no sync API and half-sync
  designs leak.
- Single event loop, single process, until phase 10 proves otherwise.

### Dependency policy

A dependency is justified when it removes a problem that is not the problem you
are here to learn. `asyncpg` removes the wire protocol — fine, not the point.
A SQL builder would remove SQL generation, which *is* the point — so there is
none, and [`pyrest/query/sql_fragment.py`](pyrest/query/sql_fragment.py) is
hand-written. The current set is in [`pyproject.toml`](pyproject.toml); adding to
it is a decision that gets a line in the relevant module README.

### Upstream drift

Upstream moves. Re-sync the `In PostgREST` sections **at phase boundaries only**,
never continuously — continuous re-syncing is an infinite task that displaces the
build. Record the upstream commit you are porting against at the top of each
module README when you open its phase.

---

## 3. Verification infrastructure

Full design in [`probe/README.md`](probe/README.md). The summary that matters
for reading this plan:

**Two oracles, not one.**

1. **The real binary.** `postgrest` built from this checkout, run against the same
   database as the port, same request, responses diffed. This is the primary
   oracle and it is unusually good: it is the actual program you are learning.
2. **Upstream's own black-box suite.** [`test/io/`](../test/io/) is 3,475 lines of
   Python across 123 test functions that launch `POSTGREST_BIN` as a subprocess
   and assert over HTTP. [`test/io/config.py`](../test/io/config.py) resolves that
   binary with `shutil.which("postgrest")` — so the port's console script makes
   the entire suite run against the port unchanged. Upstream wrote your
   acceptance tests before you arrived.

[`test/spec/`](../test/spec/) is 15,486 lines of Haskell holding 1,264 examples.
It is not directly runnable against the port. Cases are ported to
[`tests/`](tests/) selectively, for **behavioural intent only** — never
upstream's implementation mechanics — and every port is logged in
[`probe/corpus/MANIFEST.md`](probe/corpus/MANIFEST.md).

**Five verdicts.** `PASS`, `DIVERGENT`, `NOT-IMPLEMENTED`,
`ORACLE-DISAGREEMENT`, `ERROR`. `NOT-IMPLEMENTED` is a distinct, honest status:
not a crash, not a skip. A skipped case reads as a passing case at a glance, and
that is how a rebuild quietly stops being verified.

**Oracle disagreement is the interesting verdict.** When the binary and the io
suite disagree, or when the binary disagrees with upstream's documented
behaviour, you have found either a documentation bug or a real one. Those go to
`probe/corpus/quarantine/`, and they are the most likely source of your first
upstream contribution — see §7.

---

## 4. Phases

| # | Name | Delivers | Milestone — something a human can watch |
|---|---|---|---|
| 0 | Harness | `probe` runner, normalization, verdicts, corpus | One command prints an HTTP response beside the exact SQL that produced it |
| 1 | The pipeline | `App.hs` understood; a server that boots and 501s | You narrate a GET through all seven stages, naming the function at each |
| 2 | Schema cache | what the server knows about a database | You run upstream's catalog queries in `psql` and read the result unaided |
| 3 | ApiRequest | the query-string DSL | You parse a hostile `select=` by hand and the server agrees with you |
| 4 | Plan | request + schema → typed AST | You draw the embedding tree for a 3-level nested request before running it |
| 5 | Query | AST → SQL. **The wall.** | You predict the exact SQL for an embedded read, including the `LATERAL`s |
| 6 | MainTx | transactions, roles, GUCs, RLS | You show a policy reading `request.jwt.claims`, then break it deliberately |
| 7 | Response & Error | the contract surface | You predict status and headers for 20 edge cases and beat 90% |
| 8 | Auth | JWT → role | You forge a token that should fail, and name the line that stops it |
| 9 | Config & CLI | three sources, one precedence rule | Same setting from env, file, and DB; you predict the winner |
| 10 | Runtime | state, reload, listener, sockets | `NOTIFY` in psql, new table queryable with no restart — and you predicted the delay |
| 11 | Observability | logs, metrics, the event vocabulary | You trace one request from an `Observation` value to a log line to a metric |
| 12 | Contribution | merged PRs | Your name in [`../CHANGELOG.md`](../CHANGELOG.md) |

**Why this order.** Most-concrete-and-verifiable first, pipeline order second.

Phase 2 precedes phase 3 deliberately, against pipeline order. The schema cache
is the most concrete thing in the system: real queries against a real catalog,
checkable in `psql` on day one, with results you can read with your eyes. Every
later phase consumes it. Starting at the parser instead means starting with the
component whose output you cannot check without the component that comes after it.

Phase 9 (config) is late even though phase 1 needs config to boot. The resolution
is deliberate: phase 1 builds only the handful of settings needed to start a
server, hardcoded and marked `TODO(phase 9)`. The full three-source precedence
machinery is 805 lines of upstream logic and is its own phase. Do not let it
sprawl backwards into phase 1.

---

## 5. Per-phase detail

### Phase 0 — Harness

**Goal.** Make checking a belief cost seconds. Everything downstream assumes this
is trustworthy, which is exactly why you build it yourself and do not delegate it.

**Build.** [`probe/adapter.py`](probe/adapter.py) (binary and port behind one
interface) · [`probe/normalize.py`](probe/normalize.py) (pure, unit-tested) ·
[`probe/verdict.py`](probe/verdict.py) · [`probe/trace.py`](probe/trace.py)
(correlate PG log statements to requests) · [`probe/corpus.py`](probe/corpus.py)
· [`probe/runner.py`](probe/runner.py) (`run`, `trace`, `record`, `quarantine`) ·
`probe/corpus/phase-0/` cases · `probe/corpus/MANIFEST.md`.

**Read.** [`test/io/postgrest.py`](../test/io/postgrest.py) — how upstream
launches and waits for the binary; copy this rather than inventing it ·
[`test/io/config.py`](../test/io/config.py) · [`test/io/conftest.py`](../test/io/conftest.py)
(the fixture set you will reuse) · the PostgreSQL manual on `log_statement` and
`log_line_prefix` · [`nix/README.md`](../nix/README.md) §Testing.

**Docs.** `docs/probe/explanation/predict-then-check.md` ·
`docs/probe/reference/verdicts.md` (scope ledger) ·
`docs/probe/how-to/add-a-case.md`.

**Exit.** `probe trace` shows a response and its SQL side by side · every
normalization function has a unit test · **a deliberately wrong expectation
reports `DIVERGENT`** (the harness is proven able to fail) · an unbuilt endpoint
reports `NOT-IMPLEMENTED`, not `ERROR` and not a skip · you can build and run the
real `postgrest` binary from this checkout.

### Phase 1 — The pipeline

**Goal.** The map before the territory. One request, seven stages, named
functions. Everything after this is zooming in on one box.

**Read.** [`App.hs`](../src/PostgREST/App.hs) top to bottom — 337 lines, the
composition root, and the shortest path to seeing the whole shape. Note
`postgrestResponse` at line 186: the seven stages are literally sequential
statements in one function. Then [`Main.hs`](../main/Main.hs),
[`Cors.hs`](../src/PostgREST/Cors.hs), [`Network.hs`](../src/PostgREST/Network.hs),
[`Unix.hs`](../src/PostgREST/Unix.hs).

**Predict first.** Which stage rejects `GET /nonexistent_table`? Which rejects
`?select=)))`? Which rejects a malformed JWT? Write all three down before
reading. You will get at least one wrong, and that wrong answer is the most
useful minute of the phase.

**Build.** [`pyrest/app.py`](pyrest/app.py) with all seven stages present as
functions that raise `NotImplementedError` · a server that boots, binds, and
returns 501 with an honest body · `pyrest/cli.py` minimal `run` · enough config
to start, hardcoded, marked `TODO(phase 9)`.

**Docs.** `explanation/seven-stages.md` · `explanation/config-is-re-read-per-request.md`
· `reference/stages.md` (ledger) · `how-to/trace-one-request.md` ·
`tutorials/serve-one-table.md`.

**Exit.** Server boots and is reachable · `probe run` on `phase-1/` reports
`NOT-IMPLEMENTED` for every case, cleanly · you can name the type crossing each
of the seven boundaries without looking · `reference/stages.md` accounts for all
seven.

### Phase 2 — Schema cache

**Goal.** What the server knows about your database, and how it found out.
1,228 lines upstream — the largest module in the project.

**Read.** [`SchemaCache.hs`](../src/PostgREST/SchemaCache.hs) — read the SQL
first, the Haskell second. Extract each catalog query into `psql` and run it
against a real database before trying to understand the decoder. Then
`SchemaCache/{Identifiers,Table,Relationship,Routine,Representations}.hs`.

**Build.** `pyrest/schemacache/` in dependency order: `identifiers` → `tables` →
`relationships` → `routines` → `representations` → `__init__` (the loader).

**Docs.** `explanation/what-the-server-must-know.md` ·
`explanation/relationship-inference.md` · `reference/catalog-queries.md` (ledger)
· `reference/cache-contents.md` · `how-to/run-the-catalog-queries-by-hand.md` ·
`tutorials/read-your-own-schema.md`.

**Exit.** `--dump-schema` output matches the real binary's for the io suite's
fixture database, after normalization · every catalog query upstream runs has a
row in the ledger with a status · relationship cardinality is correct for a
schema containing a M2M join table and two FKs to the same table.

### Phase 3 — ApiRequest

**Goal.** The query-string DSL, as a grammar. 864 lines upstream, and the module
where "it's just query parameters" stops being true.

**Read.** [`ApiRequest/QueryParams.hs`](../src/PostgREST/ApiRequest/QueryParams.hs)
· `ApiRequest/Types.hs` (the vocabulary — read this first, it names everything
else) · `ApiRequest/Preferences.hs` · `ApiRequest/Payload.hs` ·
[`RangeQuery.hs`](../src/PostgREST/RangeQuery.hs) ·
[`MediaType.hs`](../src/PostgREST/MediaType.hs) ·
[`ApiRequest.hs`](../src/PostgREST/ApiRequest.hs) last, since it assembles the rest.

**Build.** `types` → `media_type` → `range_query` → `preferences` → `payload` →
`query_params` → `__init__`.

**Docs.** `explanation/why-a-hand-written-parser.md` ·
`explanation/parse-versus-resolve.md` · `reference/query-grammar.md` ·
`reference/operators.md` (ledger) · `reference/prefer-header.md` (ledger) ·
`reference/select-modifiers.md` · `how-to/add-an-operator.md` ·
`tutorials/parse-a-hostile-query-string.md`.

**Exit.** Every operator in the ledger has a status and a case · malformed input
produces the same PGRST code and message as the binary · `Prefer` parsing matches
for every token in the ledger · the grammar reference is complete enough that you
can parse a novel query string on paper and the parser agrees.

### Phase 4 — Plan

**Goal.** Request plus schema becomes a typed AST. 1,162 lines. This is where
resource embedding — the feature PostgREST is known for — actually happens.

**Read.** `Plan/Types.hs` first (the post-resolution vocabulary) ·
`Plan/ReadPlan.hs` · `Plan/MutatePlan.hs` · `Plan/CallPlan.hs` ·
`Plan/Negotiate.hs` · then [`Plan.hs`](../src/PostgREST/Plan.hs) itself, which is
long and worth two passes: one for the read path, one for everything else.

**Build.** `types` → `read_plan` → `mutate_plan` → `call_plan` → `negotiate` →
`__init__`.

**Docs.** `explanation/the-embedding-tree.md` (**diagram required**) ·
`explanation/disambiguation.md` · `explanation/coercion-resolution.md` ·
`reference/plan-types.md` (ledger) · `reference/negotiation.md` ·
`how-to/draw-an-embedding-tree.md` · `tutorials/plan-a-three-level-request.md`.

**Exit.** Embedding tree for a 3-level nested request matches the binary's
behaviour · ambiguous embed produces the same 300 and the same hint text ·
content negotiation returns the same 406 conditions · you can draw the tree for
a novel nested request before running it and be right.

### Phase 5 — Query — **the wall**

**Goal.** AST becomes SQL. Expect this phase to take longer than any two others
combined, and budget for that rather than being surprised by it.

**Read.** `Query/SqlFragment.hs` (712 lines — escaping and fragment composition;
read every function, this is the security boundary) · `Query/QueryBuilder.hs`
(the recursive `LATERAL` + json aggregation that makes embedding one statement) ·
`Query/Statements.hs` · `Query/PreQuery.hs` ·
[`Query.hs`](../src/PostgREST/Query.hs) (`MainQuery` has five fields: `tx_vars`,
`pre_req`, `main`, `openapi`, `explain` — know what each is for).

**Build.** `sql_fragment` (with an escaping test suite before anything consumes
it) → `query_builder` → `statements` → `pre_query` → `__init__`.

**Docs.** `explanation/embedding-as-lateral-json.md` (**diagram required**) ·
`explanation/one-statement-per-request.md` ·
`explanation/escaping-is-the-security-boundary.md` · `reference/fragments.md`
(ledger) · `reference/generated-sql.md` · `how-to/diff-generated-sql.md` ·
`tutorials/predict-the-sql.md`.

**Exit.** **SQL-text parity** for every case in `phase-5/`, not merely row
parity · every fragment in the ledger has a status · a hostile identifier
(quotes, backslashes, null bytes, unicode) is escaped identically to upstream,
with a test per class · you can predict the SQL for an embedded read from the
request alone.

### Phase 6 — MainTx

**Goal.** The transaction is the unit of a request. This is the phase where RLS
stops being a Postgres feature you have read about.

**Read.** [`MainTx.hs`](../src/PostgREST/MainTx.hs) · `Query/PreQuery.hs` again,
now for `txVarQuery` specifically · [`docs/references/transactions.rst`](../docs/references/transactions.rst)
· the PostgreSQL manual on `SET LOCAL`, `set_config`, and row security.

**Build.** `pyrest/maintx.py` · the pool in `pyrest/runtime/app_state.py` (the
minimum needed; the rest is phase 10).

**Docs.** `explanation/one-transaction-per-request.md` ·
`explanation/how-rls-sees-the-request.md` (**diagram required**) ·
`reference/transaction-variables.md` (ledger) · `reference/isolation-and-rollback.md`
· `how-to/write-a-policy-that-reads-claims.md` · `tutorials/watch-a-transaction.md`.

**Exit.** Every GUC upstream sets appears in the ledger and in the same order in
the transaction · `Prefer: tx=rollback` leaves no trace · an RLS policy reading
`request.jwt.claims` behaves identically against both servers · isolation level
config takes effect, provably.

### Phase 7 — Response & Error

**Goal.** Status and headers *are* the API. Two modules, one phase, because they
are the same surface seen from the success and failure sides.

**Read.** [`Response.hs`](../src/PostgREST/Response.hs) ·
`Response/GucHeader.hs` · `Response/Performance.hs` ·
[`Error.hs`](../src/PostgREST/Error.hs) (713 lines) · `Error/Types.hs` ·
[`docs/references/errors.rst`](../docs/references/errors.rst) — then check the
docs against the source, and quarantine any disagreement.
`Response/OpenAPI.hs` (454 lines) may be deferred within the phase; if you defer
it, say so in the ledger.

**Build.** `error/types` → `error/__init__` → `response/guc_header` →
`response/performance` → `response/__init__` → `response/openapi`.

**Docs.** `explanation/the-contract-surface.md` · `explanation/sql-can-set-headers.md`
· `explanation/errors-carry-remediation.md` · `explanation/error-body-shape.md` ·
`reference/status-codes.md` (ledger) · `reference/response-headers.md` (ledger) ·
`reference/pgrst-codes.md` (ledger) · `reference/pg-error-mapping.md` ·
`reference/openapi-output.md` · plus both how-tos and tutorials.

**Exit.** Every PGRST code in the ledger with a status · `Content-Range` correct
for empty, partial, full, and out-of-range · response GUCs set status and headers
· 20 predicted edge cases, ≥90% right, recorded with your predictions.

### Phase 8 — Auth

**Goal.** Bearer token to Postgres role, and every point along the way that can
refuse.

**Read.** [`Auth.hs`](../src/PostgREST/Auth.hs) · `Auth/Jwt.hs` ·
`Auth/JwtCache.hs` · `Auth/Types.hs` · `Cache/Sieve.hs` (the cache underneath) ·
`Config/JSPath.hs` (how a nested role claim is addressed) ·
[`docs/references/auth.rst`](../docs/references/auth.rst).

**Build.** `auth/types` → `runtime/sieve` → `auth/jwt` → `auth/jwt_cache` →
`auth/__init__`.

**Docs.** `explanation/jwt-to-role.md` · `explanation/why-caching-verified-tokens-is-safe.md`
· `reference/claims.md` (ledger) · `reference/jwt-config.md` ·
`how-to/use-a-nested-role-claim.md` · `tutorials/forge-a-token-that-fails.md`.

**Exit.** Upstream's JWT io tests pass against the port · every algorithm in the
ledger has a status · expired, wrong-audience, wrong-algorithm, and
wrong-signature tokens each produce upstream's exact code and message · cache hit
and miss are both observable and correct.

### Phase 9 — Config & CLI

**Goal.** Three sources, one precedence rule, and a clean line between what can
reload and what cannot. 805 lines upstream.

**Read.** [`Config.hs`](../src/PostgREST/Config.hs) · `Config/Database.hs` ·
`Config/JSPath.hs` · `Config/PgVersion.hs` · `Config/Proxy.hs` ·
[`CLI.hs`](../src/PostgREST/CLI.hs) (four commands: `CmdRun`, `CmdDumpConfig`,
`CmdDumpSchema`, `CmdReady`) · [`docs/references/configuration.rst`](../docs/references/configuration.rst)
· upstream's own config fixtures in [`test/io/configs/`](../test/io/configs/).

**Build.** `config/pg_version` → `config/jspath` → `config/proxy` →
`config/__init__` (file and env) → `config/database` → `cli` (all four commands).

**Docs.** `explanation/three-sources-and-precedence.md` ·
`explanation/reloadable-versus-restart.md` · `reference/options.md` (ledger —
this one is large and it must be exhaustive) · `reference/conf-grammar.md` ·
`reference/cli.md` (ledger) · `how-to/configure-from-the-database.md` ·
`tutorials/make-one-setting-fight-itself.md`.

**Exit.** `--dump-config` byte-identical to the binary's after normalization, for
every config in `test/io/configs/` · precedence correct where all three sources
set the same option · the options ledger accounts for every option upstream
accepts · invalid values produce upstream's error text.

### Phase 10 — Runtime

**Goal.** The server changes its own state while serving. This is the phase where
the port stops being a request function and becomes a server.

**Read.** [`AppState.hs`](../src/PostgREST/AppState.hs) ·
[`Listener.hs`](../src/PostgREST/Listener.hs) ·
[`Debounce.hs`](../src/PostgREST/Debounce.hs) (25 lines, and worth reading twice
— the pattern is the whole reload story) · [`Admin.hs`](../src/PostgREST/Admin.hs)
· [`Client.hs`](../src/PostgREST/Client.hs) · `Unix.hs` signal handlers again ·
[`docs/references/listener.rst`](../docs/references/listener.rst) ·
[`docs/references/admin_server.rst`](../docs/references/admin_server.rst) ·
[`docs/references/connection_pool.rst`](../docs/references/connection_pool.rst).

**Build.** `runtime/timeit` → `runtime/debounce` → `runtime/app_state` (full) →
`runtime/listener` → `runtime/admin` → `runtime/client` → wire signals in
`pyrest/unix.py`.

**Docs.** `explanation/state-that-changes-under-you.md` ·
`explanation/reload-without-restart.md` (**diagram required**) ·
`explanation/readiness-versus-liveness.md` · `reference/app-state.md` (ledger) ·
`reference/admin-endpoints.md` (ledger) · `how-to/reload-the-schema-cache.md` ·
`tutorials/add-a-table-without-restarting.md`.

**Exit.** `NOTIFY` makes a new table queryable with no restart · `SIGUSR1` and
`SIGUSR2` do what upstream's do · admin endpoints match, including status codes
during a slow cache load · connection loss recovers with backoff and the same
`Retry-After` hint · upstream's `test_replica.py` and the reload tests in
`test_io.py` pass.

### Phase 11 — Observability

**Goal.** One event vocabulary, two sinks. The 38 constructors of
[`Observation.hs`](../src/PostgREST/Observation.hs) are the complete list of
things this server considers worth saying about itself, and reading it is the
fastest way to see what the maintainers think matters.

**Read.** `Observation.hs` (all 38 constructors) · `Logger.hs` ·
`Logger/Apache.hs` · `Metrics.hs` ·
[`docs/references/observability.rst`](../docs/references/observability.rst) ·
[`test/observability/`](../test/observability/).

**Build.** `observability/observation` → `observability/apache` →
`observability/logger` → `observability/metrics` → wire the observer through
`app_state`.

**Docs.** `explanation/one-vocabulary-two-sinks.md` ·
`explanation/what-to-log-and-what-to-count.md` · `reference/observations.md`
(ledger — all 38) · `reference/metrics.md` (ledger) · `reference/log-formats.md`
· `how-to/trace-an-event-to-a-metric.md` · `tutorials/watch-the-server-talk.md`.

**Exit.** All 38 observations in the ledger with level, sink, and status · log
lines match at each level after normalization · metric names and labels match the
binary's `/metrics` output · `Server-Timing` present and plausible.

### Phase 12 — Contribution

Not a phase you reach; a track you have been running since phase 2. See §7.

**Exit.** A merged PR. Written by you, unaided — see §8.

---

## 6. Risks and standing decisions

**The wall is phase 5.** SQL generation is 1,000+ lines of upstream logic whose
output must match textually, and the recursive embedding builder is genuinely
hard. Mitigations: SQL-text parity is the gate, so you cannot fool yourself with
row-equality; `sql_fragment` gets its escaping tests before anything uses it; and
`phase-5/` is the largest corpus directory by design. If the phase stalls, split
it — plain reads, then embedded reads, then mutations, then RPC — and keep the
gate on each slice rather than lowering it.

**Scope creep has one defence: the ledgers.** Every catalog-style reference doc
lists every item in its domain with a status. `out of scope` is a legitimate,
recorded status. `planned (phase N)` is a legitimate, recorded status. What is
not legitimate is an item that is simply absent, because that is
indistinguishable from completeness and it is how a rebuild starts lying.

**Normalization bugs masquerade as parity bugs.** You will lose hours to a
`Date` header or JSON key ordering before you learn this. That is why every
function in `probe/normalize.py` is pure and unit-tested, and why normalization
is built in phase 0 rather than accreted.

**Async is not free.** `asyncpg` forces async, and async leaks upward through
every layer. Committing to it at phase 1 is cheaper than converting at phase 6.

**Upstream drift.** Re-sync `In PostgREST` sections at phase boundaries, never
continuously. Record the upstream commit per module when its phase opens.

**Haskell will be slow to read at first.** You have not written it, and this is a
codebase that uses `Protolude`, lens, and monad transformers freely. Level 1 of
[`READING.md`](READING.md) exists for exactly this, and the honest expectation is
that phase 1 takes longer than its size suggests because it is really a
Haskell-reading phase wearing a pipeline phase's clothes. That cost is paid once.

---

## 7. Contribution starts at phase 2, not phase 12

Waiting until the rebuild is finished means never contributing. Real
contributions available long before the end:

| From | Contribution | Why you are qualified |
|---|---|---|
| phase 2 | **Doc fixes to [`../docs/`](../docs/)** | You are reading upstream docs against upstream source. Every disagreement you find is a real doc bug. |
| phase 3 | **Cases for [`test/io/`](../test/io/)** | It is Python, it is 123 tests over a large surface, and you are generating edge cases for a living. |
| phase 5 | **Quarantined divergences as issue reports** | An oracle disagreement, minimized to a reproducer, is a high-quality bug report. |
| phase 7 | **Error-message and hint improvements** | You will have read every error path and know which hints do not help. |
| phase 9+ | **Small fixes in modules you have ported** | Having rebuilt a module, you are one of a small number of people who understand it. |

Start with [`../CONTRIBUTING.md`](../CONTRIBUTING.md) and read it properly:
commits must be self-contained, rebased, prefixed from
[`nix/tools/gitTools.nix`](../nix/tools/gitTools.nix), and carry their tests,
docs, and changelog entry in the same commit as the code.

## 8. The AI boundary on contributions

Restating it here because this is the section you will be in when it matters.

Upstream's [`CONTRIBUTING.md`](../CONTRIBUTING.md) forbids AI-assisted
contributions. Everything in `ramp/` may be AI-assisted; nothing sent to
PostgREST may be. That includes patch text, tests, doc prose, issue bodies, and
PR descriptions.

This is not merely a constraint. By phase 5 you will understand the ported
modules well enough to write the patch yourself, and if you do not, the patch
should not be sent yet.

---

## 9. Cadence

- **One phase in flight.** No exceptions. Two half-phases is zero phases.
- **Never advance on red.** An exit criterion that is inconvenient is still an
  exit criterion. If one is genuinely wrong, change it in this file, in its own
  commit, with the reason — then advance.
- **One TODO item = one commit**, code and test together.
- **Predict before reading.** Every phase, in writing.
- **Docs before the phase closes.** A phase with `planned` docs is open.
- **At each phase boundary:** re-sync `In PostgREST` sections, update the
  module's upstream commit line, run the full corpus (not just this phase's), and
  re-read this file's §6.
