# READING

A levelled curriculum, paced against the phases in [`PLAN.md`](PLAN.md).

You are starting new to both Haskell and Postgres internals. That is a normal
place to start and it changes only one thing about this plan: two of the levels
below are load-bearing rather than optional, and phase 1 will feel slower than
its size suggests because it is really a Haskell-reading phase in disguise. That
cost is paid once.

---

## How to use this

**Build first, read second.** Every level is placed *at* the phase that makes it
concrete. Reading level 4 before phase 5 means reading about SQL generation with
no SQL generation in front of you, and it will not stick.

**One anchor per level.** The anchor is the thing you actually finish. Everything
else is support: consult it, do not complete it. A level with three anchors is a
level you will abandon.

**Never front-load.** Each module's `TOREAD.md` holds exactly its slice of this
file. If you find yourself three chapters ahead of the build, stop reading and go
write code.

**Checkpoints are honest.** "You can explain X unaided" means out loud, to
nobody, without notes. If you cannot, the level is not done — which is fine, and
much better than discovering it in phase 5.

**Skip aggressively where you already know something.** These levels assume no
prior Haskell and user-level Postgres. Where that is wrong about you, skip to the
checkpoint and test yourself against it.

---

## Map

| Level | Theme | Anchor | Paced with |
|---|---|---|---|
| 0 | Python you will lean on | asyncio + dataclasses docs | before phase 0 |
| 1 | **Reading Haskell** | Hutton, *Programming in Haskell* ch 1–8 | phases 1–2, ongoing |
| 2 | Postgres as a system | Rogov, *PostgreSQL Internals* ch 1–3 | phase 2 |
| 3 | Parsers and grammars | Nystrom, *Crafting Interpreters* ch 4–6 | phases 3–4 |
| 4 | Relational thinking and SQL generation | Fontaine, *The Art of PostgreSQL* | phase 5 |
| 5 | Transactions, roles, RLS | PostgreSQL docs ch 13 + §5.9 | phase 6 |
| 6 | HTTP as a contract | RFC 9110 §9, §15 | phase 7 |
| 7 | Tokens and verification | RFC 7519 | phase 8 |
| 8 | Concurrency and mutable server state | Marlow, *Parallel and Concurrent Programming in Haskell* ch 7–10 | phase 10 |
| 9 | Testing culture | Claessen & Hughes, *QuickCheck* (paper) | phase 0, revisited throughout |
| **A** | *Parallel track:* the Haskell ecosystem | Diehl, *What I Wish I Knew…* | phases 2–12 |
| **B** | *Parallel track:* PostgREST itself | its own docs and merged PRs | continuous, **required before phase 12** |

---

## Level 0 — The Python you will lean on

**Goal.** Remove the two ways this port can be slowed down by Python rather than
by PostgREST: async, and modelling algebraic data types.

**Anchor.** The standard library docs for `asyncio` (the "Coroutines and Tasks"
and "Synchronization Primitives" pages) and `dataclasses`. Read them as
reference, then write one throwaway script: a `frozen=True` dataclass union
consumed by `match`, and an `asyncio.Lock` protecting a mutable object across an
`await`.

**Support.** `asyncpg` docs (connections, pools, `LISTEN`). Starlette docs
(applications, requests, responses, middleware). Caleb Hattingh, *Using Asyncio
in Python* — if async is genuinely new, read chapters 1–3 before anything else in
this file.

**Checkpoint.** You can explain, unaided: why `asyncpg` forces the whole port to
be async; what `match` gives you over `isinstance` chains for a dataclass union;
and when an `asyncio.Lock` is actually necessary on a single event loop.

---

## Level 1 — Reading Haskell

**Goal.** Read PostgREST's source without translating it word by word. You are
**not** learning to write Haskell. The target is fluent reading, which is a much
smaller skill and reachable in weeks rather than months.

**Anchor.** Graham Hutton, *Programming in Haskell*, 2nd ed., chapters 1–8. Do
the exercises in 4–7; they are short and they are what makes pattern matching and
recursion feel ordinary instead of clever.

**Course.** University of Pennsylvania **CIS 194, Introduction to Haskell** —
lecture notes and homework are publicly posted, and the assignments are
well-scoped. Use it as an alternative anchor if you prefer courses to books.

**Support, in the order you will need it.**

- Miran Lipovača, *Learn You a Haskell for Great Good!* — free online. Gentler
  than Hutton; good for a second pass on typeclasses.
- Brent Yorgey, *Typeclassopedia* — the map of `Functor`/`Applicative`/`Monad`
  and friends. Read it when you first hit `<$>`, `<*>`, and `traverse` in
  upstream source and want to know what family they belong to.
- Bryan O'Sullivan, Don Stewart, John Goerzen, *Real World Haskell* — free
  online. Dated in places, but the only one of these that shows you code shaped
  like production code.
- **`protolude` on Hackage.** Read its module docs early. Upstream sets
  `NoImplicitPrelude` and imports `Protolude` everywhere, so the functions in
  scope are *not* the standard `Prelude`'s. Not knowing this costs an afternoon.

**Reading order for the source itself.** Start with
[`Version.hs`](../src/PostgREST/Version.hs) and
[`Debounce.hs`](../src/PostgREST/Debounce.hs) — both tiny and complete. Then
[`RangeQuery.hs`](../src/PostgREST/RangeQuery.hs) (121 lines, pure, no monads to
speak of). Only then [`App.hs`](../src/PostgREST/App.hs).

**What to skip.** Do not study monad transformers, `lens`, or type-level
programming as topics. When `ExceptT`, `WriterT`, or a lens operator appears,
learn just that construct, in place, from `App.hs`'s use of it. Studying them
first is a months-long detour that phase 1 does not need.

**Checkpoint.** You can read [`App.hs`](../src/PostgREST/App.hs) top to bottom and
narrate what each function does, including `postgrestResponse`'s seven sequential
stages; and you can say what `runWriterT . handleError . runExceptT` is doing at
line 159 without looking up any of the three.

---

## Level 2 — Postgres as a system, not an interface

**Goal.** Postgres has a catalog you can query, a type system you must respect,
and a permission model the whole of PostgREST's security rests on. Phase 2 reads
the catalog; this level is why the queries look like that.

**Anchor.** Egor Rogov, *PostgreSQL 14 Internals* (Postgres Professional
publishes it as a free PDF; later editions exist for 16 and 17 — any is fine),
chapters 1–3: the cluster, relations, and how a table is physically laid out.
Stop after 3; the rest is for a different project.

**Course.** Carnegie Mellon **15-445/645, Database Systems** (Andy Pavlo) —
lectures are public. Watch the lectures on relational model, storage, and query
execution. Skip the rest for now; you can come back to the join-algorithm
lectures at phase 5 with much more context.

**Primary docs — these are the real reading.** The PostgreSQL manual, chapters:
**System Catalogs** (`pg_class`, `pg_attribute`, `pg_constraint`, `pg_proc`,
`pg_namespace`, `pg_type`) and **Information Schema**. You do not read these
front to back; you read them beside
[`SchemaCache.hs`](../src/PostgREST/SchemaCache.hs), one catalog at a time, as
that file queries them.

**Support.** Alex Petrov, *Database Internals* — for the storage and distributed
chapters if the Rogov material leaves you wanting more. Martin Kleppmann,
*Designing Data-Intensive Applications* ch 1–3 — for why any of this is shaped
the way it is; useful background, not needed for the build.

**Checkpoint.** You can write, unaided, a query against `pg_class` and
`pg_attribute` that lists a table's columns with their types and nullability; and
you can explain why PostgREST reads the catalog directly instead of using
`information_schema`.

---

## Level 3 — Parsers and grammars

**Goal.** PostgREST's query string is a small language with a real grammar, and
upstream parses it with parser combinators
([`QueryParams.hs:23`](../src/PostgREST/ApiRequest/QueryParams.hs) imports
`Text.ParserCombinators.Parsec`). Phase 3 rebuilds that parser. This level is so
that you rebuild a parser rather than a pile of `split()` calls.

**Anchor.** Robert Nystrom, *Crafting Interpreters* — free online — chapters 4–6
(scanning, representing code, parsing expressions). Ignore that it is about a
programming language; the machinery is identical and the writing is the clearest
available on the subject.

**Papers, and they are short and worth it.**

- Daan Leijen & Erik Meijer, *Parsec: Direct Style Monadic Parser Combinators for
  the Real World* — the library upstream uses, explained by its author. Read this
  to understand what `try`, `<|>`, and backtracking cost, because those decisions
  are visible in `QueryParams.hs`.
- Graham Hutton & Erik Meijer, *Monadic Parser Combinators* — the underlying
  idea, from first principles.

**Support.** The `parsec` docs on Hackage, consulted per combinator. Python's
standard `re` docs for the places a regex is genuinely the right tool.

**Checkpoint.** You can write the grammar of PostgREST's `select=` parameter in
BNF from reading the source, including nested embeds, aliases, casts, and JSON
paths; and you can explain what `try` protects against and where a missing `try`
would change accepted input.

---

## Level 4 — Relational thinking and SQL generation

**Goal.** Phase 5 generates SQL that must match upstream's textually. To do that
you have to think in the same SQL upstream thinks in, which is more advanced than
most application SQL: `LATERAL`, correlated subqueries, `json_agg`, CTEs, `RETURNING`.

**Anchor.** Dimitri Fontaine, *The Art of PostgreSQL*. Read the query-writing
chapters. This is the book that moves you from SQL-as-data-retrieval to
SQL-as-a-language, which is the shift phase 5 requires.

**Primary docs.** The PostgreSQL manual on `SELECT` — specifically the
`LATERAL` subquery section — plus **JSON Functions and Operators**
(`json_agg`, `json_build_object`, `row_to_json`, `coalesce` around aggregates) and
**Aggregate Functions**. Read `LATERAL` twice. It is the mechanism that turns a
tree of embedded resources into one statement, and
[`QueryBuilder.hs`](../src/PostgREST/Query/QueryBuilder.hs) is unreadable without it.

**Support.** CMU 15-445 lectures on query execution and joins — much more useful
now than at level 2. The PostgreSQL manual on `EXPLAIN`, since phase 5's corpus
compares plans as an advisory signal.

**Checkpoint.** You can write, unaided, a query returning authors each with a JSON
array of their books, using `LATERAL` and `json_agg`, and explain why that shape
is chosen over a plain `LEFT JOIN` with client-side grouping.

---

## Level 5 — Transactions, roles, and row-level security

**Goal.** Phase 6 is where PostgREST's security model becomes real: the server
switches role inside a transaction, sets the JWT claims as a GUC, and lets RLS
policies read them. Every part of that sentence needs to be solid.

**Anchor.** PostgreSQL manual, **Concurrency Control** (chapter 13) — read
transaction isolation properly, including what Repeatable Read actually
guarantees — and **Row Security Policies** (§5.9). Then do it by hand: create a
table, a policy, two roles, and break your own policy on purpose.

**Primary docs.** `SET` / `SET LOCAL` and `set_config` / `current_setting`;
**Database Roles** and `SET ROLE`; **Server Configuration** for how GUCs are
scoped.

**Upstream's own docs, read critically.**
[`docs/references/transactions.rst`](../docs/references/transactions.rst) and
[`docs/explanations/db_authz.rst`](../docs/explanations/db_authz.rst). Check them
against the source as you read. Any disagreement you find is a real doc bug and
a candidate first contribution (see [`PLAN.md`](PLAN.md) §7).

**Checkpoint.** You can explain the full chain from `Authorization: Bearer …` to a
policy expression reading `request.jwt.claims`, naming every step; and you can
explain why `SET LOCAL` rather than `SET`, and what would break otherwise.

---

## Level 6 — HTTP as a contract

**Goal.** Phase 7's gate is status codes and headers. PostgREST is unusually
rigorous about HTTP semantics, and "roughly the right status" is not parity.

**Anchor.** RFC 9110, *HTTP Semantics* — §9 (methods) and §15 (status codes).
Reference reading, not cover to cover. Note that upstream's
[`Negotiate.hs`](../src/PostgREST/Plan/Negotiate.hs) cites RFC 7231 §3.4, which
RFC 9110 obsoletes; the content-negotiation rules are equivalent, and knowing
both numbers saves confusion when reading the source.

**Support.** RFC 9111 (caching) for `ETag` and `Cache-Control`, relevant to
[`Cache/Sieve.hs`](../src/PostgREST/Cache/Sieve.hs). RFC 8288 (`Link`) and the
`Content-Range` and `Range` sections of RFC 9110 — `Content-Range` on a
collection response is where most people's HTTP knowledge turns out to be
approximate, and phase 7 will find that out.

**Upstream docs.** [`docs/references/api/`](../docs/references/api/) and
[`docs/references/errors.rst`](../docs/references/errors.rst).

**Checkpoint.** You can state, unaided, what `Content-Range` should be for an
empty result, a partial result, a full result, and an out-of-range request; and
when PostgREST returns 200 versus 206, and 201 versus 200 on a write.

---

## Level 7 — Tokens and verification

**Goal.** Phase 8 verifies JWTs. Small surface, high stakes, and the failure
modes are the interesting part.

**Anchor.** RFC 7519, *JSON Web Token*. Short. Read it completely, including the
security considerations, which are the part that matters.

**Support.** RFC 7515 (JWS — signatures), RFC 7517 (JWK — key sets and `kid`
selection). PyJWT docs for algorithms and the verification options.
[`docs/references/auth.rst`](../docs/references/auth.rst) and
[`docs/explanations/external_auth.rst`](../docs/explanations/external_auth.rst).

**Checkpoint.** You can explain, unaided, why the `alg` header must never be
trusted to select the verification algorithm, what `kid` is for, and what
specifically makes caching a *verified* token safe while caching an
*authorization decision* would not be.

---

## Level 8 — Concurrency and state that changes underneath you

**Goal.** Phase 10 is the phase where the port becomes a server: a config that
reloads, a schema cache that swaps, a listener thread, signals. Upstream does
this with `IORef`, `TMVar`, and STM; the port does it on one event loop. To make
that translation deliberately rather than accidentally, you need to know what
upstream's tools guarantee.

**Anchor.** Simon Marlow, *Parallel and Concurrent Programming in Haskell* —
free online — chapters 7–10 (concurrency basics, `MVar`, STM). Read for the
guarantees, not to write Haskell concurrency.

**Support.** Python `asyncio` synchronization-primitives docs, re-read now that
you have something real to protect. The PostgreSQL manual on `LISTEN` / `NOTIFY`
and `asyncpg`'s listener API.
[`docs/references/listener.rst`](../docs/references/listener.rst),
[`docs/references/connection_pool.rst`](../docs/references/connection_pool.rst),
[`docs/references/admin_server.rst`](../docs/references/admin_server.rst).

**Checkpoint.** You can explain what `atomicWriteIORef` guarantees and what it
does not, why [`Debounce.hs`](../src/PostgREST/Debounce.hs) uses an `MVar` as a
flag rather than a queue, and which of upstream's synchronization points genuinely
need a lock in the single-loop port and which do not.

---

## Level 9 — Testing culture

**Goal.** Phase 0 builds the harness. This level is the thinking behind it, and it
is placed first because a harness built without it becomes a pile of hand-written
expectations, which is the failure mode this whole project is designed against.

**Anchor.** Koen Claessen & John Hughes, *QuickCheck: A Lightweight Tool for
Random Testing of Haskell Programs* (ICFP 2000). Short, foundational, and it will
change how you write the corpus — properties over examples, wherever a property
exists.

**Support.** Hypothesis docs (property-based testing in Python) — reach for it in
phase 3 for the parser and phase 5 for escaping, where random input finds things
your examples will not. pytest docs on fixtures and parametrization. Brian Okken,
*Python Testing with pytest*, if pytest itself is unfamiliar.

**Read upstream's tests as literature.** [`test/io/`](../test/io/) is 3,475 lines
of Python that you will run unchanged against your port; read
[`test/io/postgrest.py`](../test/io/postgrest.py) and
[`test/io/conftest.py`](../test/io/conftest.py) closely, because you are about to
copy their approach. [`test/spec/`](../test/spec/) holds 1,264 hspec examples;
skim `test/spec/Feature/Query/QuerySpec.hs` for the *shape* of behavioural
assertions.

**Checkpoint.** You can state the difference between a test that asserts
behaviour and one that asserts implementation, and classify ten examples from
`test/spec/` correctly — because only the first kind may be ported (see
[`probe/corpus/MANIFEST.md`](probe/corpus/MANIFEST.md)).

---

## Track A — The Haskell ecosystem (parallel, phases 2–12)

Contribution happens in Haskell, so reading fluency has to grow into
library-level familiarity. This runs alongside the build, a little at a time.

- **Stephen Diehl, *What I Wish I Knew When Learning Haskell*** — anchor. Treat
  as a reference and read the sections matching what upstream uses: extensions,
  monad transformers, `Text` versus `String` versus `ByteString`.
- **Library docs on Hackage, as you meet them:** `protolude`, `hasql` and
  `hasql-pool` (phases 6, 10), `parsec` (phase 3), `aeson` (throughout),
  `jose-jwt` (phase 8), `warp` and `wai` (phase 1), `optparse-applicative`
  (phase 9), `configurator-pg` (phase 9).
- **Upstream's own build tooling:** [`nix/README.md`](../nix/README.md). You need
  this to run the Haskell suites, and you need it for phase 12.
- **Checkpoint (before phase 12):** you can build the project from this checkout,
  run `postgrest-test-spec` and `postgrest-test-io`, and make a one-line change
  to a Haskell module and see it take effect.

## Track B — PostgREST itself (continuous, required before phase 12)

The project is a community with opinions, conventions, and history. Arriving
without that context is how good patches get rejected.

- **[`docs/`](../docs/) in this repo** — the user-facing documentation, which
  builds to postgrest.org. Read [`docs/explanations/architecture.rst`](../docs/explanations/architecture.rst)
  at phase 1 and the `docs/references/` page matching each phase as you reach it.
  Read them *against the source* and quarantine every disagreement.
- **[`CHANGELOG.md`](../CHANGELOG.md)** — 79KB of what the maintainers considered
  worth changing. Skim the last two releases at each phase boundary; it is the
  cheapest way to learn what the project cares about.
- **Merged PRs.** Pick five merged PRs touching the module you are porting and
  read them fully — discussion, review comments, and the final diff. The review
  comments teach the conventions that [`CONTRIBUTING.md`](../CONTRIBUTING.md)
  does not spell out.
- **[`CONTRIBUTING.md`](../CONTRIBUTING.md) and
  [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md)** — read properly before phase 12,
  including the AI policy, which governs everything you send upstream (see
  [`PLAN.md`](PLAN.md) §8).
- **GitHub Discussions** — how users actually get confused. A rich source of
  doc-fix contributions.
- **Checkpoint (before phase 12):** you can name the commit-message prefixes the
  project requires and where they are defined, state the PR structuring rules
  from memory, and point to one doc bug you found yourself.

---

## How this file gets refined

This is the project-wide curriculum. It is *sliced* per module:

- **`modules/<module>/TOREAD.md`** — that module's slice: which levels, which
  chapters, which upstream source files, in what order, plus your own earlier
  explanation docs, which become required reading for later modules. That
  compounding is the point.
- **`modules/<module>/PREREQUISITES.md`** — the gate *before* the module: concepts
  you must already be able to explain, each pointing at the level here that
  teaches it.

Read the slice, not this file, once you are building.

---

## Citation index

Every resource above, one line each, so you can find exact editions yourself.
Tags: **(T)** textbook · **(C)** course · **(P)** paper · **(D)** docs ·
**(B)** blog/essay/reference-work.

**Haskell**
- Graham Hutton — *Programming in Haskell*, 2nd ed. (T)
- University of Pennsylvania — *CIS 194: Introduction to Haskell* (C)
- Miran Lipovača — *Learn You a Haskell for Great Good!* (T, free online)
- Bryan O'Sullivan, Don Stewart, John Goerzen — *Real World Haskell* (T, free online)
- Brent Yorgey — *Typeclassopedia* (B; Haskell Wiki, originally in *The Monad.Reader* issue 13)
- Stephen Diehl — *What I Wish I Knew When Learning Haskell* (B)
- Simon Marlow — *Parallel and Concurrent Programming in Haskell* (T, free online)
- Hackage — `protolude`, `hasql`, `hasql-pool`, `parsec`, `aeson`, `jose-jwt`, `warp`, `wai`, `optparse-applicative`, `configurator-pg` (D)

**Databases and Postgres**
- Egor Rogov — *PostgreSQL 14 Internals* (T, free PDF from Postgres Professional; later editions exist for 16 and 17)
- Dimitri Fontaine — *The Art of PostgreSQL* (T)
- Carnegie Mellon University — *15-445/645: Database Systems* (C, public lectures)
- Alex Petrov — *Database Internals* (T)
- Martin Kleppmann — *Designing Data-Intensive Applications* (T)
- The PostgreSQL Global Development Group — *PostgreSQL Documentation*: System Catalogs, Information Schema, Concurrency Control (ch 13), Row Security Policies (§5.9), Database Roles, Server Configuration, `SELECT`/`LATERAL`, JSON Functions and Operators, Aggregate Functions, `LISTEN`/`NOTIFY`, `SET`/`SET LOCAL`, `EXPLAIN` (D)

**Parsing**
- Robert Nystrom — *Crafting Interpreters* (T, free online)
- Daan Leijen, Erik Meijer — *Parsec: Direct Style Monadic Parser Combinators for the Real World* (P, Utrecht University technical report, 2001)
- Graham Hutton, Erik Meijer — *Monadic Parser Combinators* (P, University of Nottingham technical report, 1996)

**HTTP and tokens**
- IETF — RFC 9110, *HTTP Semantics* (D)
- IETF — RFC 9111, *HTTP Caching* (D)
- IETF — RFC 8288, *Web Linking* (D)
- IETF — RFC 7231, *HTTP/1.1: Semantics and Content* (D; obsoleted by 9110, cited by upstream)
- IETF — RFC 7519, *JSON Web Token (JWT)* (D)
- IETF — RFC 7515, *JSON Web Signature (JWS)* (D)
- IETF — RFC 7517, *JSON Web Key (JWK)* (D)

**Python**
- Caleb Hattingh — *Using Asyncio in Python* (T)
- Brian Okken — *Python Testing with pytest* (T)
- Python Software Foundation — `asyncio`, `dataclasses`, `re` documentation (D)
- Project docs — `asyncpg`, Starlette, uvicorn, PyJWT, pytest, Hypothesis (D)

**Testing**
- Koen Claessen, John Hughes — *QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs* (P, ICFP 2000)

**PostgREST**
- PostgREST contributors — official documentation, built from [`docs/`](../docs/) in this repo (D)
- PostgREST contributors — [`CONTRIBUTING.md`](../CONTRIBUTING.md), [`CHANGELOG.md`](../CHANGELOG.md), [`nix/README.md`](../nix/README.md) (D)
- PostgREST — GitHub Discussions, merged pull requests, issue tracker (B)

**A note on completeness.** Every entry above is a work I am confident exists
under that author and title; editions and exact subtitles are worth verifying
yourself, and free-online status can change. Conference talks by the maintainers
exist and are worth finding, but I have not listed specific ones because I cannot
verify their titles — search the project's discussions for talk links rather than
trusting a title from this file. If any entry turns out not to exist as described,
delete it here rather than substituting from memory; a curriculum with a fake
citation in it stops being trustworthy everywhere else.
