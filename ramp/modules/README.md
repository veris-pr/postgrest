# modules — one guide per module

Twelve modules, mirroring [`../../src/PostgREST/`](../../src/PostgREST/)'s
taxonomy. Every one of upstream's 57 modules is claimed by exactly one row.

Each module folder holds five files with five distinct jobs. Keeping them distinct
matters — the most common failure is a single sprawling README that is a gate, a
work order, a checklist, and a reading list at once, and is therefore used as none
of them.

| File | Job | When you read it |
|---|---|---|
| `PREREQUISITES.md` | **gate** — what you must already understand | before the phase opens |
| `README.md` | **what** — the module, its concepts, its parity traps | at the start, then when confused |
| `HOWTO.md` | **how** — ordered work with per-step verification | continuously while building |
| `TODO.md` | **checklist** — commit-sized items with acceptance criteria | continuously while building |
| `TOREAD.md` | **curriculum slice** — what to read, just ahead of the build | at each step boundary |

| Module | Ports | Phase | LOC upstream |
|---|---|---|---|
| [`pipeline`](pipeline/README.md) | `App.hs`, `Main.hs`, `Cors/Network/Unix.hs` | 1 | ~450 |
| [`schemacache`](schemacache/README.md) | `SchemaCache.hs` + `SchemaCache/*` | 2 | ~1,650 |
| [`apirequest`](apirequest/README.md) | `ApiRequest.hs` + `ApiRequest/*`, `RangeQuery.hs`, `MediaType.hs` | 3 | ~1,900 |
| [`plan`](plan/README.md) | `Plan.hs` + `Plan/*` | 4 | ~1,450 |
| [`query`](query/README.md) | `Query.hs` + `Query/*` | 5 | ~1,200 |
| [`maintx`](maintx/README.md) | `MainTx.hs` | 6 | 273 |
| [`response`](response/README.md) | `Response.hs` + `Response/*` | 7 | ~800 |
| [`error`](error/README.md) | `Error.hs`, `Error/Types.hs` | 7 | 851 |
| [`auth`](auth/README.md) | `Auth.hs` + `Auth/*` | 8 | ~300 |
| [`config`](config/README.md) | `Config.hs` + `Config/*`, `CLI.hs`, `Version.hs` | 9 | ~1,200 |
| [`runtime`](runtime/README.md) | `AppState/Listener/Debounce/Admin/Client/TimeIt.hs`, `Cache/Sieve.hs` | 10 | ~950 |
| [`observability`](observability/README.md) | `Observation/Logger/Metrics.hs`, `Logger/Apache.hs` | 11 | ~450 |

The harness is not a module — it is phase 0 and lives in
[`../probe/`](../probe/README.md).

LOC figures are approximate sums for orientation only; they exist to tell you where
the work actually is, and the answer is `schemacache`, `apirequest`, and `plan`,
with `query` being smaller than its difficulty suggests.
