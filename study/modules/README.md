# modules — the study folders

One folder per module group, in phase order. Each contains the same five files,
and they answer different questions:

| File | Question | When you read it |
|---|---|---|
| `PREREQUISITES.md` | Am I ready? | **Before** the phase starts |
| `README.md` | What is this module? | First, to orient |
| `TOREAD.md` | What should I read? | Alongside, stage by stage |
| `HOWTO.md` | How do I study it? | Throughout — it is the work order |
| `TODO.md` | What exactly do I do? | Throughout — one item at a time |

The harness lives separately at [`../probe/`](../probe/) with the same five
files, because it is built rather than studied.

---

| Phase | Module | Covers | LOC |
|---|---|---|---|
| 0 | [`../probe/`](../probe/) | *the harness* | — |
| 1 | [`pipeline/`](pipeline/) | `App.hs` and the shape of the whole system | 337 |
| 2 | [`schemacache/`](schemacache/) | `SchemaCache.hs` + Identifiers, Table, Relationship, Routine, Representations | 1,600 |
| 3 | [`apirequest/`](apirequest/) | `ApiRequest.hs` + Types, QueryParams, Preferences, Payload | 1,769 |
| 4 | [`plan/`](plan/) | `Plan.hs` + Types, ReadPlan, MutatePlan, CallPlan, Negotiate | 1,524 |
| 5 | [`query/`](query/) | `Query.hs` + QueryBuilder, SqlFragment, Statements, PreQuery | 1,243 |
| 6 | [`maintx/`](maintx/) | `MainTx.hs` — transactions, roles, GUCs, RLS | 273 |
| 7 | [`response/`](response/) | `Response.hs` + OpenAPI, GucHeader, Performance, MediaType, RangeQuery | 1,154 |
| 7 | [`error/`](error/) | `Error.hs` + `Error/Types.hs` | 851 |
| 8 | [`auth/`](auth/) | `Auth.hs` + Jwt, JwtCache, Types, `Config/JSPath.hs` | 349 |
| 9 | [`config/`](config/) | `Config.hs` + Database, Proxy, PgVersion, `CLI.hs` | 1,273 |
| 10 | [`runtime/`](runtime/) | `AppState`, `Listener`, `Debounce`, `Cache/Sieve`, `Unix`, `Network`, `Cors`, `TimeIt`, `Client`, `Version` | 1,112 |
| 11 | [`observability/`](observability/) | `Observation`, `Logger`, `Logger/Apache`, `Metrics`, `Admin` | 569 |

Phase 12 (contribution) has no module — by then the whole codebase is the module.

---

## Why this order

**Most-concrete-and-verifiable first, then pipeline order.**

`schemacache` comes second, before the parser, even though it sits third in the
request path. It is the most concrete thing in the system — real queries against
a real catalog, checkable in `psql` on day one — and every later phase reads it.

`auth` comes eighth even though it runs *first* at runtime, because the claims it
produces only make sense once you know they become GUCs that row-security
policies read. That is Phase 6.

`error` comes seventh because it catalogues failures produced by phases 1, 3, 4,
and 6. You cannot reproduce an error you do not know how to cause.

`observability` comes last because its event vocabulary maps almost
one-to-one onto every module before it — which makes it the study's closing
self-assessment as well as its final module.

---

Full detail, exit criteria, and milestones: [`../PLAN.md`](../PLAN.md).
