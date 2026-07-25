# ramp — learning PostgREST by rebuilding it in Python

You want to contribute to [PostgREST](https://github.com/PostgREST/postgrest).
PostgREST is 12,054 lines of Haskell across 57 modules, and it turns HTTP
requests into SQL against a live Postgres catalog. Reading it will not teach it
to you. Rebuilding it will.

This directory is that rebuild: a Python port of PostgREST, built module by
module against the real source, with every step verified by running the real
`postgrest` binary side by side with yours and diffing the results.

**This is not a toy.** The target is behavioural parity, verified mechanically,
not "something that broadly works like PostgREST". The point of aiming at parity
is that it is the only target that forces you to understand the parts you would
otherwise skip.

---

## Before anything else: the AI policy

[`CONTRIBUTING.md`](../CONTRIBUTING.md) in this repository adopts
[Gentoo's AI policy](https://wiki.gentoo.org/wiki/Project:Council/AI_policy).
PostgREST **forbids contributing content created with AI assistance.**

That splits this scaffold cleanly in two, and the split is load-bearing:

| | AI assistance | Why |
|---|---|---|
| **This directory** — the port, its tests, these docs | allowed, and [`KICKSTART.md`](KICKSTART.md) is built for it | It is your private study material. It never leaves your machine. |
| **Anything sent to PostgREST** — patches, tests, docs, issue text, PR descriptions | **hand-written by you, no exceptions** | Project policy. Violating it wastes maintainer time and burns your credibility on arrival. |

Phase 12 and the contribution track in [`PLAN.md`](PLAN.md) both restate this at
the point where you would otherwise forget. The scaffold is designed so that by
the time you have something worth upstreaming, you understand it well enough to
write it yourself unaided — which is the actual goal, policy or no policy.

---

## Doctrine

Six rules. They are repeated throughout these files because each one is a
mistake that is easy to make and expensive to undo.

**1. The real repo is the source of truth.** Not the docs, not the spec, not
your memory of how REST-over-SQL ought to work, and not this scaffold. When
behaviour is ambiguous, read [`../src/PostgREST/`](../src/PostgREST/). Before
guessing, before debugging blind, before asking anyone. The source is right
here and it always answers.

**2. Parity is tiered.** Not everything matters equally:

| Tier | Scope | Status |
|---|---|---|
| **Behavioural** | status, headers, response body, error codes for a given request | **hard gate.** A phase does not pass while this is red. |
| **SQL text** | the exact SQL sent to Postgres | **hard gate from phase 5.** Same rows by a different query means you did not understand the query. |
| **Internals** | module structure, function names, log line text | **advisory.** Diff it as a learning tool; never block on it. |
| **Performance** | latency, memory, throughput | **out of scope.** See below. |

**3. Concept over mechanism.** Haskell has things Python does not, and pretending
otherwise produces bad ports. Each one gets a *stated analog*, decided once and
recorded in [`PLAN.md`](PLAN.md) §2:

| Upstream | Analog here |
|---|---|
| `IORef`/`TMVar`/STM for shared state | a single-event-loop `AppState` object; `asyncio.Lock` only where the invariant needs it |
| `ExceptT` + `Either` short-circuiting | exceptions with a mirrored hierarchy, caught at the one place `App.hs` catches them |
| Algebraic data types (`data Action = …`) | frozen dataclasses in a union, matched with `match` |
| `Snippet` (composable, parameterised SQL) | a `Fragment` type carrying text plus params — **never** f-strings |
| lens / `Protolude` | explicit accessors, standard library |

What is *not* ported is written down too. Absence is a decision, never an
oversight, and the place it gets recorded is the `In PostgREST` section that
closes every explanation doc.

**4. Verification before construction.** The harness exists before the thing it
verifies. Phase 0 builds [`probe/`](probe/) with the port stubbed out entirely,
and it is finished when a deliberately wrong prediction reports `DIVERGENT` —
that is, when the harness is proven able to fail.

**5. Documentation is a phase deliverable.** A phase with green tests and unwritten
docs is not done. The docs are not a write-up of the work; they are where the
understanding gets banked in a form that survives you forgetting it. See
[`docs/README.md`](docs/README.md).

**6. Read just ahead, never far ahead.** Reading sticks when the code makes it
concrete and evaporates when it does not. Every module has a `TOREAD.md` holding
exactly its slice of the curriculum. Nobody front-loads three textbooks.

---

## Layout

| Path | What it is | Ports |
|---|---|---|
| [`PLAN.md`](PLAN.md) | the followable plan: 13 phases, exit criteria, risks | — |
| [`READING.md`](READING.md) | levelled curriculum with a citation index | — |
| [`HOWTO.md`](HOWTO.md) | the outer loop: running a phase, resuming cold, the divergence protocol | — |
| [`PREREQUISITES.md`](PREREQUISITES.md) | project-wide entry gate | — |
| [`KICKSTART.md`](KICKSTART.md) | delegation prompt for mechanical TODO items | — |
| [`probe/`](probe/) | differential harness, corpus, MANIFEST ledger | `test/io/` |
| [`modules/`](modules/README.md) | one guide per module: README, HOWTO, TODO, TOREAD, PREREQUISITES | — |
| [`docs/`](docs/README.md) | one Diátaxis tree per module | — |
| [`pyrest/`](pyrest/) | **the port** | `../src/PostgREST/` |
| [`tests/`](tests/) | unit suite | `../test/spec/` (intent only) |

The port's own module map, with its source of truth per row:

| Module | Ports | Phase | Guide |
|---|---|---|---|
| [`pyrest/app.py`](pyrest/app.py) + `cors,network,unix` | [`App.hs`](../src/PostgREST/App.hs), [`Main.hs`](../main/Main.hs), `Cors/Network/Unix.hs` | 1 | [pipeline](modules/pipeline/README.md) |
| [`pyrest/schemacache/`](pyrest/schemacache/) | [`SchemaCache.hs`](../src/PostgREST/SchemaCache.hs) + `SchemaCache/*` | 2 | [schemacache](modules/schemacache/README.md) |
| [`pyrest/apirequest/`](pyrest/apirequest/) | [`ApiRequest.hs`](../src/PostgREST/ApiRequest.hs) + `ApiRequest/*`, `RangeQuery.hs`, `MediaType.hs` | 3 | [apirequest](modules/apirequest/README.md) |
| [`pyrest/plan/`](pyrest/plan/) | [`Plan.hs`](../src/PostgREST/Plan.hs) + `Plan/*` | 4 | [plan](modules/plan/README.md) |
| [`pyrest/query/`](pyrest/query/) | [`Query.hs`](../src/PostgREST/Query.hs) + `Query/*` | 5 | [query](modules/query/README.md) |
| [`pyrest/maintx.py`](pyrest/maintx.py) | [`MainTx.hs`](../src/PostgREST/MainTx.hs) | 6 | [maintx](modules/maintx/README.md) |
| [`pyrest/response/`](pyrest/response/) | [`Response.hs`](../src/PostgREST/Response.hs) + `Response/*` | 7 | [response](modules/response/README.md) |
| [`pyrest/error/`](pyrest/error/) | [`Error.hs`](../src/PostgREST/Error.hs), `Error/Types.hs` | 7 | [error](modules/error/README.md) |
| [`pyrest/auth/`](pyrest/auth/) | [`Auth.hs`](../src/PostgREST/Auth.hs) + `Auth/*` | 8 | [auth](modules/auth/README.md) |
| [`pyrest/config/`](pyrest/config/) + `cli,version` | [`Config.hs`](../src/PostgREST/Config.hs) + `Config/*`, `CLI.hs`, `Version.hs` | 9 | [config](modules/config/README.md) |
| [`pyrest/runtime/`](pyrest/runtime/) | `AppState/Listener/Debounce/Admin/Client/TimeIt.hs`, `Cache/Sieve.hs` | 10 | [runtime](modules/runtime/README.md) |
| [`pyrest/observability/`](pyrest/observability/) | `Observation/Logger/Metrics.hs`, `Logger/Apache.hs` | 11 | [observability](modules/observability/README.md) |

All 57 modules in `../src/PostgREST/` appear in exactly one row. That is checked,
not asserted — the check is in [`HOWTO.md`](HOWTO.md).

---

## Quickstart

```bash
cd ramp && python3 -m venv .venv && . .venv/bin/activate && pip install -e '.[dev]'
```

Confirm the console script resolves, because this is the whole verification story:

```bash
python -c "import shutil; print(shutil.which('postgrest'))"
```

Then read, in this order: [`PREREQUISITES.md`](PREREQUISITES.md) →
[`PLAN.md`](PLAN.md) → [`READING.md`](READING.md) level 0 →
[`HOWTO.md`](HOWTO.md) → [`probe/HOWTO.md`](probe/HOWTO.md), and start phase 0.

Do not start phase 1 before phase 0 is green. The temptation to write the fun
part first is exactly what this ordering exists to resist.

---

## Explicitly out of scope

Named here so that not doing them is a decision rather than a slow accumulation
of guilt:

- **Performance of any kind.** No latency, throughput, or memory target. Upstream
  is a compiled, threaded, `-O2` Haskell binary. Chasing its numbers in Python
  would consume the whole project and teach nothing about PostgREST.
- **Windows.** Unix sockets and signals are used freely.
- **The Nix toolchain.** Upstream's dev environment is Nix-based
  ([`../nix/README.md`](../nix/README.md)); the port uses a plain venv. You will
  still need Nix to run upstream's Haskell test suites, and phase 12 requires it.
- **Being a usable product.** Nobody deploys this. It is a lens.
- **Ports of upstream's implementation mechanics.** Behaviour is copied;
  internal structure is copied only where it aids understanding. Upstream tests
  that assert on internals are not ported — see
  [`probe/corpus/MANIFEST.md`](probe/corpus/MANIFEST.md).
