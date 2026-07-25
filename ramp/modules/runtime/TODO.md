# TODO — runtime

Phase 10. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same
commit.

Delegable: `timeit`, `debounce`, `client`. **Not** `app_state` or `listener` — the
concurrency translation is a design decision.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 9 green: `--dump-config` matches for every fixture; no `TODO(phase 9)` markers
      remain; options ledger exhaustive
- [ ] Phase 9's `reloadable-versus-restart.md` is written — this phase depends on it
- [ ] `probe run --all` green for phases 0–9

## Predict

- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 1–4, committed before reading
      `AppState.hs`
      — *accept:* question 1 gives a number in milliseconds and what determines it

## Small modules

- [ ] `timeit.py` — elapsed seconds plus result
- [ ] `client.py` — HTTP client backing `--ready`
      — *accept:* phase 9's `--ready` command works end to end against a running server

## debounce.py

- [ ] Port [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) — worker plus flag
      — *accept:* **ten triggers in rapid succession cause exactly one action run**,
        tested. This is the test the whole reload story rests on
- [ ] The debounce interval matches upstream's
      — *accept:* read from source; it is part of the reload timing

## The concurrency translation — write it down first

- [ ] Enumerate every piece of shared state and decide per piece: plain attribute or
      lock-protected, with the criterion being whether an invariant spans an `await`
      — *accept:* the list is a comment in `app_state.py` **and** a table in
        `reference/app-state.md`; "locked everything" is not an acceptable answer

## app_state.py — full

- [ ] Pool, upgraded from phase 6's minimum: retry, backoff, `get_next_delay`
      — *accept:* `Retry-After` on 503 matches the binary's value
- [ ] Schema cache plus status (`SCacheStatus` equivalent)
- [ ] **Atomic cache swap** — readers see old or new, never partial
      — *accept:* a test issues requests during a reload and asserts consistency; this is
        one of the few genuine invariants
- [ ] Live config, replaceable on reload
      — *accept:* only the reloadable set from phase 9 changes; restart-only settings do
        not
- [ ] JWT cache from phase 8, wired here
- [ ] PG version, observer slot (filled in phase 11)

## Startup ordering

- [ ] `schema_cache_loader` → `wait_for_schema_cache_init` → **then** the main socket, as
      [`App.hs:103`](../../../src/PostgREST/App.hs) does
      — *accept:* a listening server always has a cache; `/ready` is false until then

## listener.py

- [ ] Dedicated LISTEN connection triggering the debounced loader
- [ ] Exponential backoff on connection failure
      — *accept:* kill the connection; it returns with increasing delays and `NOTIFY`
        works afterwards
- [ ] Separate handling for schema-cache versus config notifications
      — *accept:* `DBListenerGotSCacheMsg` and `DBListenerGotConfigMsg` distinguish them
        upstream; the port does too
- [ ] Read `DBListenBugCallQueryFix` and either port the workaround or record why not
      — *accept:* a decision, not an omission
- [ ] Connection cleanup on failure

## admin.py

- [ ] Second socket, TCP and unix, from config
- [ ] `/live` — checking the socket **and** the main task, as `checkMainAppLive` does
- [ ] `/ready` — false during a slow cache load while `/live` is true
      — *accept:* the slow-load case tested explicitly; this is the operationally
        important one
- [ ] `/config` — `--dump-config` output over HTTP
- [ ] `/schema-cache`
- [ ] Metrics slot, empty until phase 11
- [ ] The admin server is **supervised**, not merely started
      — *accept:* a test kills it and asserts the failure is detectable; upstream has
        `AdminServerCrashedObs` for exactly this

## Signals

- [ ] `SIGUSR1` → schema-cache reload
- [ ] `SIGUSR2` → config reload
- [ ] `SIGINT` / `SIGTERM` → graceful shutdown closing **both** sockets and removing unix
      socket files
      — *accept:* no orphan processes or socket files after 20 cycles

## Reload timing — the milestone

- [ ] Measure `NOTIFY` → new table queryable
      — *accept:* compared against your §0 prediction and against
        `sleep_until_postgrest_scache_reload()`'s 0.3s in
        [`test/io/postgrest.py`](../../../test/io/postgrest.py)
- [ ] Upstream's reload tests pass
      — *accept:* a slower port fails them, and that failure is parity information rather
        than a flaky test

## Verify

- [ ] `probe run corpus/phase-10/` green
- [ ] Upstream's [`test_replica.py`](../../../test/io/test_replica.py) passes
- [ ] The reload tests in [`test_io.py`](../../../test/io/test_io.py) pass
- [ ] `probe run --all` green for phases 0–9
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/state-that-changes-under-you.md` — with `In PostgREST`, including the
      STM-to-event-loop translation
- [ ] `explanation/reload-without-restart.md` — **diagram mandatory**, including the
      debounce
- [ ] `explanation/readiness-versus-liveness.md`
- [ ] `reference/app-state.md` — **ledger**, every piece of state, who writes it, lock
      decision
- [ ] `reference/admin-endpoints.md` — **ledger**, every endpoint and status
- [ ] `how-to/reload-the-schema-cache.md` — three ways, with measured timings
- [ ] `tutorials/add-a-table-without-restarting.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
