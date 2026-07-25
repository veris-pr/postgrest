# HOWTO — pipeline

Phase 1. Gate: [`PREREQUISITES.md`](PREREQUISITES.md). Reading:
[`TOREAD.md`](TOREAD.md). Checklist: [`TODO.md`](TODO.md).

**Not delegable.** The output of this phase is a map in your head. Delegating it
produces working code and no map, and every later phase assumes the map.

---

## 0. Predict, before you read anything

Write these down. In a file, committed, so you cannot revise them silently.

1. Which stage rejects `GET /nonexistent_table`?
2. Which stage rejects `GET /items?select=)))`?
3. Which stage rejects `Authorization: Bearer garbage`?
4. Which stage rejects `Accept: application/xml`?
5. Does a request with no `Authorization` header reach the database?

You will get at least one wrong. That wrong answer is the most useful minute of
the phase, and it only works if the prediction is written first.

## 1. Read `App.hs` end to end

337 lines, twice. First pass: `run` (line 82) — sockets, admin server, listener,
the initial schema-cache load, then Warp. Second pass: `postgrest` (147) and
`postgrestResponse` (186) — the seven stages.

For each of the seven, write down the **type that crosses the boundary**. Not the
function name — the type. That list is the map, and it is what
`reference/stages.md` becomes.

*Verify:* you can recite the seven stages and their types with the file closed.

## 2. Read the small supporting modules

[`Main.hs`](../../../main/Main.hs) (21 lines — note *why* it sets line buffering),
[`Network.hs`](../../../src/PostgREST/Network.hs),
[`Cors.hs`](../../../src/PostgREST/Cors.hs),
[`Unix.hs`](../../../src/PostgREST/Unix.hs).

These are your Haskell-reading warm-up: small, concrete, and mostly free of monad
transformers.

## 3. `network.py` first

Pure, testable, no dependencies. The natural first thing to build in the whole
project.

*Verify:* `pytest tests/pipeline/test_network.py`. Compare special-hostname
handling against upstream's — `*`, `*4`, `!4`, `*6`, `!6` each mean something
specific, and there is a `isSpecialHostName` predicate to match.

## 4. The seven stages as stubs

Before any of them do anything: write all seven in `app.py` with real signatures,
real type annotations, and `raise NotImplementedError`.

*Why before the server:* it forces you to commit to the types, which is where the
understanding is. Getting a server responding first and adding stages later means
discovering at phase 4 that your `ActionPlan` boundary was in the wrong place.

*Verify:* `mypy --strict pyrest/app.py` clean with every stage unimplemented.

## 5. Minimal config to boot

Only what `run` needs: host, port, unix socket path, and the db URI. Hardcoded, in
one dataclass, every field marked `TODO(phase 9)`.

*Gotcha:* resist adding options as you notice them. The full config is 805 lines
upstream and it will consume this phase if you let it. If you need an option to
boot, add it; otherwise write it in [`TODO.md`](TODO.md) under phase 9.

## 6. The ASGI app and the 501 path

Wire the middleware, bind the socket, and let the `NotImplementedError` from stage
1 become a 501 with an honest body naming the unimplemented stage.

*Verify:* the server starts; `curl` gets a 501 naming the stage; `probe run
corpus/phase-1/` reports `NOT-IMPLEMENTED` for every case, cleanly, with no
`ERROR`.

*Gotcha:* middleware nesting. Upstream is `traceHeader (cors (app))`. In Starlette
the middleware added last runs outermost — verify with a request carrying both a
trace header and an `Origin`, on a preflight, since preflight short-circuits.

## 7. The lifecycle

Socket binding (TCP and unix), the server-name header, graceful shutdown, and the
`bracket`-equivalent cleanup. Upstream is careful here: sockets close on exception,
and `checkMainAppLive` inspects both the socket and the main thread.

*Verify:* start and stop 20 times with no orphaned processes or leftover socket
files. The adapter from phase 0 already does this — reuse it.

*Gotcha:* a unix socket file left behind makes the next start fail confusingly.
Upstream checks `doesPathExist`; do the same.

## 8. Cors

Do not use Starlette's `CORSMiddleware` defaults. Read
[`Cors.hs`](../../../src/PostgREST/Cors.hs) and match its allowed-header list and
preflight response exactly.

*Verify:* a preflight and a simple request both match the binary, header for
header, under `probe run`.

## 9. Documentation — the phase is not done without it

- `explanation/seven-stages.md` — the diagram is mandatory. End with the
  `In PostgREST` section.
- `explanation/config-is-re-read-per-request.md` — what the re-read buys, what it
  costs.
- `reference/stages.md` — the ledger: all seven, with upstream function, input
  type, output type, port status.
- `how-to/trace-one-request.md`
- `tutorials/serve-one-table.md` — write last, test from a clean checkout.

---

## Done when

Every box in [`TODO.md`](TODO.md), plus [`../../PLAN.md`](../../PLAN.md) phase 1's
exit criteria:

- server boots and is reachable on both TCP and a unix socket
- `probe run corpus/phase-1/` is all `NOT-IMPLEMENTED`, no `ERROR`
- you can name the type crossing each of the seven boundaries, unaided
- `reference/stages.md` accounts for all seven
- CORS preflight matches the binary
- every doc off `planned`

## Gotchas worth a day each

**Reading `App.hs` while still learning Haskell is slow, and that is correct.**
Budget for it. This phase is 450 lines of Haskell reading and maybe 200 lines of
Python. If it feels disproportionate, that is because it is a Haskell-reading phase
wearing a pipeline phase's clothes, and the cost is paid once.

**Do not "improve" the pipeline shape.** Upstream's ordering is load-bearing: auth
before parse means an unauthorized request never has its body parsed; capturing the
role before the error path means failed requests still log a role. Both look
arbitrary and neither is.

**Async from the start.** `asyncpg` forces it. Converting a sync pipeline at phase 6
costs more than writing it async now with nothing in it.

**501 is not the same as 500.** An unimplemented stage must be distinguishable from
a crash in both the response and the harness verdict, exactly as
`NOT-IMPLEMENTED` is distinguishable from `ERROR`.
