# HOWTO — runtime

Phase 10. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Partly delegable: `timeit`, `debounce`, and `client` are small and mechanical. `app_state`
and `listener` involve the concurrency translation and are not.

---

## 0. Predict

1. `NOTIFY` fires in `psql`. How long until a new table is queryable? Write a number in
   milliseconds and say what determines it.
2. During a slow schema-cache load, what should `/live` return? What should `/ready`?
3. Ten `NOTIFY`s arrive in one second. How many cache reloads should happen?
4. Which of upstream's shared-state pieces genuinely need a lock in a single-event-loop
   port?

Question 1 is the phase's milestone. Question 4 is the phase's real design work.

## 1. `timeit.py`, `client.py`

Small, mechanical, done. `client.py` backs `--ready`, which phase 9 already wired.

## 2. `debounce.py` — read it twice, then port

About 25 lines upstream. A worker loop plus an `MVar` as a flag, collapsing a burst into
one run. The Python analog is an `asyncio.Event` and a task.

*Verify:* ten triggers in rapid succession cause exactly one action run. This is the test
that makes the reload story work.

## 3. Decide the concurrency translation — write it down first

Before touching `app_state.py`, list every piece of shared state and decide, per piece:
plain attribute, or lock-protected? The criterion is whether an invariant spans an
`await`.

*Verify:* the list is a comment in `app_state.py` and a table in `reference/app-state.md`.

*Gotcha:* this is where porting the mechanism instead of the concept costs you.
Upstream's STM exists because it has real threads; the port does not. Locks everywhere is
not "safe", it is deadlock-prone and slower, and it obscures which invariants are real.

## 4. `app_state.py` — the full version

Pool (phase 6 built it minimally), schema cache plus status, live config, JWT cache, PG
version, retry delay, observer slot.

*Gotcha:* the cache **swap** must be atomic from a reader's perspective — a request must
see the old cache or the new one, never a half-built one. That is one of the few genuine
invariants.

*Verify:* config reload changes only the reloadable set from phase 9; a request mid-reload
sees a consistent cache.

## 5. Startup ordering

`schemaCacheLoader` → `waitForSchemaCacheInit` → **then** the main socket
([`App.hs:103`](../../../src/PostgREST/App.hs)). Phase 2 asserted this; now it is real.

*Verify:* a listening server always has a cache; `/ready` is false until it does.

## 6. `listener.py`

A dedicated connection running LISTEN, with exponential backoff on failure, triggering the
debounced loader.

*Verify:* kill the listener's connection and watch it come back with increasing delays;
`NOTIFY` still works afterwards.

*Gotcha:* read `DBListenBugCallQueryFix` before assuming any of the listener's oddities are
vestigial.

## 7. `admin.py`

The second socket: `/live`, `/ready`, `/config`, `/schema-cache`, and a slot for metrics
(phase 11).

*Gotcha:* liveness and readiness are different questions. Get the slow-load case right —
live yes, ready no — because that is the case deployments depend on.

*Gotcha:* the admin server must be supervised. Upstream has an observation for it crashing
silently, and this checkout contains a fix for exactly that. Do not merely start it.

## 8. Signals

`SIGUSR1` → schema reload, `SIGUSR2` → config reload, `SIGINT`/`SIGTERM` → graceful
shutdown closing both sockets and removing socket files.

*Verify:* each signal, with the effect observed rather than assumed.

## 9. Time the reload — the milestone

`NOTIFY` in `psql`, then query the new table. Measure. Compare against your §0 prediction
and against `sleep_until_postgrest_scache_reload()`'s 0.3s in
[`test/io/postgrest.py`](../../../test/io/postgrest.py).

*Verify:* upstream's reload tests pass — they encode these timings, so a slower port fails
them, and that failure is a real signal.

## 10. Documentation

- `explanation/state-that-changes-under-you.md`
- `explanation/reload-without-restart.md` — **diagram mandatory**
- `explanation/readiness-versus-liveness.md`
- `reference/app-state.md` — ledger including the lock decisions
- `reference/admin-endpoints.md` — ledger
- `how-to/reload-the-schema-cache.md`
- `tutorials/add-a-table-without-restarting.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 10:

- `NOTIFY` makes a new table queryable with no restart, **and you predicted the delay**
- `SIGUSR1` and `SIGUSR2` behave as upstream's do
- admin endpoints match, including during a slow cache load
- connection loss recovers with backoff and the same `Retry-After`
- upstream's `test_replica.py` and the reload tests in `test_io.py` pass

## Gotchas worth a day each

**Do not port STM.** Decide per piece of state whether an invariant spans an `await`.
Locking everything is neither safe nor faithful; it is a different design with worse
properties, and it hides which invariants actually exist.

**The cache swap is a real invariant.** Readers must see old or new, never partial. This is
one of the few places a lock is genuinely warranted.

**Live and ready are not the same question.** The slow-load case — live yes, ready no — is
the one that matters operationally and the one most often got wrong.

**Upstream's reload timings are asserted in its tests.** `test/io/postgrest.py` sleeps
0.2–0.3s and expects the reload to be done. If your port is slower, those tests fail, and
that is parity information rather than a flaky test.

**The admin server dying silently is a known failure mode** with its own observation and a
recent fix in this checkout. Supervise it.
