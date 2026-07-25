# Understanding PostgREST

A structured study of the PostgREST codebase, aimed at one outcome: **you can
explain how any request becomes SQL and comes back as a response, unaided, and
you can defend the explanation against the running binary.**

This is not a rebuild. The vehicle is an **instrumented study**: you read the
Haskell in [`src/`](../src/), write down what you believe it does, and then
*check* — with probes, traced SQL, and the real server. The artifact you produce
is documentation and a probe corpus, not a second implementation.

---

## Doctrine

1. **The source is the source of truth.** `src/PostgREST/*.hs` outranks
   postgrest.org, outranks the CHANGELOG, outranks this scaffold. When they
   disagree, the Haskell is right and something else needs an issue filed.
2. **Understanding is verified, not asserted.** A claim you have not checked
   against the running binary is a guess. The [`probe/`](probe/) harness exists
   so every claim is cheap to check — that is why it is Phase 0, before any
   study.
3. **Being wrong is the signal.** The probe verdicts are built around this: a
   `DIVERGENT` result means your prediction failed, and that is the moment
   something is actually learned. A study with no `DIVERGENT` results is a study
   that only asked easy questions.
4. **Concept over syntax.** You are not learning Haskell. You are learning
   PostgREST's *ideas* — the plan AST, resource embedding, the coercion of
   request text to typed columns, the transaction/GUC dance — through Haskell.
   Read for the idea; the syntax is a toll, not a destination.
5. **Documentation is the deliverable.** A phase with missing docs is not done.
   The docs are how understanding gets banked; without them, a phase leaves
   nothing behind but a feeling of having read something.
6. **No silent gaps.** Every catalog-style reference doc is a *scope ledger*:
   every item is `understood`, `planned(phase N)`, or `out-of-scope` with a
   reason. A table listing 40 operators and quietly omitting the 41st reads as
   complete and is worse than no table.
7. **One phase in flight.** Never advance on a red exit criterion.

---

## The thing being studied

PostgREST turns a PostgreSQL database into a REST API. ~12,000 lines of Haskell
across 57 modules. The whole system is one pipeline with three rejection points:

```
   HTTP request
        │
   Auth.hs                 getAuthResult      → AuthResult{role, claims}
        │
   ApiRequest.hs           userApiRequest     → ApiRequest      ← reject 1 (parse)
        │
   Plan.hs                 actionPlan         → ActionPlan AST  ← reject 2 (schema)
        │  ↑ reads SchemaCache.hs
   Query.hs                mainQuery          → MainQuery{Snippet}
        │
   MainTx.hs               mainTx             → DbResult        ← reject 3 (db/tx)
        │
   Response.hs             actionResponse     → PgrstResponse
        │
   HTTP response                        (Error.hs renders every rejection)
```

Each rejection point answers without touching the database. **Which** point
rejects a request is as much of the contract as the error body — a PGRST100 from
the parser and a PGRST200 from the planner mean different things to a client.

Everything else in the codebase is in service of that line: config that can
reload, a schema cache that can reload, a JWT cache, an admin socket, and
observability.

---

## Study map

Eleven study modules covering all 57 Haskell modules, plus the harness. Each has
a `README` (what it is), `HOWTO` (how to study it), `PREREQUISITES` (the gate),
`TODO` (the work), and `TOREAD` (the reading slice).

| Module | Covers | LOC | Phase |
|---|---|---|---|
| [`probe/`](probe/README.md) | *the harness — no counterpart* | — | 0 |
| [`modules/pipeline/`](modules/pipeline/README.md) | `App.hs` + one request traced end to end | 337 | 1 |
| [`modules/schemacache/`](modules/schemacache/README.md) | `SchemaCache.hs` `Identifiers` `Table` `Relationship` `Routine` `Representations` | 1,600 | 2 |
| [`modules/apirequest/`](modules/apirequest/README.md) | `ApiRequest.hs` `Types` `QueryParams` `Preferences` `Payload` | 1,769 | 3 |
| [`modules/plan/`](modules/plan/README.md) | `Plan.hs` `Types` `ReadPlan` `MutatePlan` `CallPlan` `Negotiate` | 1,524 | 4 |
| [`modules/query/`](modules/query/README.md) | `Query.hs` `QueryBuilder` `SqlFragment` `Statements` `PreQuery` | 1,243 | 5 |
| [`modules/maintx/`](modules/maintx/README.md) | `MainTx.hs` — transactions, isolation, roles, GUCs, RLS | 273 | 6 |
| [`modules/response/`](modules/response/README.md) | `Response.hs` `OpenAPI` `GucHeader` `Performance` `MediaType` `RangeQuery` | 1,154 | 7 |
| [`modules/error/`](modules/error/README.md) | `Error.hs` `Error/Types.hs` | 851 | 7 |
| [`modules/auth/`](modules/auth/README.md) | `Auth.hs` `Jwt` `JwtCache` `Types` `Config/JSPath` | 349 | 8 |
| [`modules/config/`](modules/config/README.md) | `Config.hs` `Database` `PgVersion` `Proxy` `CLI.hs` | 1,273 | 9 |
| [`modules/runtime/`](modules/runtime/README.md) | `AppState` `Listener` `Debounce` `Cache/Sieve` `Unix` `Network` `Cors` `TimeIt` `Client` `Version` | 1,112 | 10 |
| [`modules/observability/`](modules/observability/README.md) | `Observation` `Logger` `Logger/Apache` `Metrics` `Admin` | 569 | 11 |

Phase 12 is contribution — it has no module of its own because by then the whole
codebase is your module.

---

## How verification works when there is nothing to build

The oracle is the **running PostgREST binary** plus the **PostgreSQL log**. The
loop is *predict, then check*:

1. You write a prediction file: this request, against this schema, produces this
   status, these headers, this body — and issues *this* SQL.
2. `probe` runs the request against the real server with `log_statement = all`,
   captures the HTTP response and the SQL PostgreSQL actually received.
3. It compares your prediction to reality and prints a verdict.

| Verdict | Meaning |
|---|---|
| `PASS` | You predicted it correctly. Understanding confirmed. |
| `DIVERGENT` | You were wrong. **This is the valuable outcome** — go read. |
| `NOT-PREDICTED` | No prediction written yet. Honest, not a skip and not a pass. |
| `ORACLE-DISAGREEMENT` | The binary and the upstream test suite disagree. Not your problem — quarantine it and file it upstream. |
| `ERROR` | The harness itself failed. Fix the harness, never the expectation. |

Details in [`probe/README.md`](probe/README.md).

---

## Quickstart

Everything runs in Docker.

```bash
docker compose -f compose.yaml -f compose.dev.yaml up -d db
```

```bash
docker compose -f compose.yaml -f compose.dev.yaml run --rm io-init
```

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe run --phase 0
```

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace 'GET /projects?select=id,name,clients(name)'
```

That last command is the one to run first. It prints the HTTP response next to
the SQL PostgREST actually emitted. Most of this study is learning to predict
that second half.

---

## Where everything lives

- [`PLAN.md`](PLAN.md) — the followable plan: study loop, conventions, 12 phases
  with exit criteria.
- [`READING.md`](READING.md) — the levelled curriculum, paced against the phases,
  with a citation index.
- [`HOWTO.md`](HOWTO.md) — the outer loop: running a phase, resuming cold, the
  surprise protocol.
- [`PREREQUISITES.md`](PREREQUISITES.md) — the project-wide entry gate.
- [`KICKSTART.md`](KICKSTART.md) — delegation prompt for the mechanical study
  tasks.
- [`docs/`](docs/) — the Diátaxis tree, one per module. This is the output.
- [`probe/`](probe/) — the harness and the prediction corpus.
- [`modules/`](modules/) — one study folder per module group.

---

## Explicitly out of scope

Absence here is a decision, not a gap:

- **Reimplementing PostgREST.** There is a Python port on this branch from an
  earlier effort; it is not part of this study and nothing here depends on it.
- **Learning to write Haskell.** Reading fluency only — enough for ADTs, pattern
  matches, `Maybe`/`Either`, records, and `do` blocks.
- **GHC internals, the RTS, and `warp`'s I/O model.** Named where they explain a
  design choice, never studied for their own sake.
- **PostgreSQL storage internals** (heap layout, WAL, vacuum). PostgREST is a
  consumer of the query layer and the catalogs; the storage layer never
  surfaces.
- **Performance analysis.** Understanding *what* the code does, not how fast.
- **The Nix and Cabal build system**, beyond what is needed to build the oracle
  binary once.
