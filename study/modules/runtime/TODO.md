# TODO — runtime

Order mirrors [`HOWTO.md`](HOWTO.md).

## Predict

- [ ] Answer the six questions in `HOWTO.md §1` before reading.
      *Accept:* committed first. **Not delegable.**
- [ ] Flag which answers you are least confident about. *Accept:* confidence
      recorded per answer — the low-confidence misses and the high-confidence
      misses need different follow-up.

## Read

- [ ] Read [`AppState.hs`](../../../src/PostgREST/AppState.hs). *Accept:* every
      mutable field explained — what changes it and when.
- [ ] Find every place the `Nothing` case of `stateSchemaCache` matters.
      *Accept:* a cited list; connected to `/ready`.
- [ ] Read [`Debounce.hs`](../../../src/PostgREST/Debounce.hs) — 19 lines.
      *Accept:* burst-collapsing explained from the code in two sentences.
- [ ] Read [`Listener.hs`](../../../src/PostgREST/Listener.hs). *Accept:* the
      connection lifecycle, the backoff schedule, and what sets
      `stateIsListenerOn`.
- [ ] Read `schemaCacheLoader` and the swap. *Accept:* you can explain why
      in-flight requests are unaffected.
- [ ] Read [`Unix.hs`](../../../src/PostgREST/Unix.hs),
      [`Network.hs`](../../../src/PostgREST/Network.hs),
      [`Cors.hs`](../../../src/PostgREST/Cors.hs),
      [`Version.hs`](../../../src/PostgREST/Version.hs),
      [`TimeIt.hs`](../../../src/PostgREST/TimeIt.hs),
      [`Client.hs`](../../../src/PostgREST/Client.hs). *Accept:* one sentence
      each on what it is for.
- [ ] Read [`Cache/Sieve.hs`](../../../src/PostgREST/Cache/Sieve.hs) as an
      algorithm; find where it is used. *Accept:* the eviction policy described
      and the call sites cited.

## Experiment — use a disposable database

- [ ] `NOTIFY pgrst, 'reload schema'` after adding a table; measure latency to
      queryable. *Accept:* measured, compared to prediction.
- [ ] Flood 100 `NOTIFY`s; count actual reloads. *Accept:* count matches
      prediction or the difference is explained.
- [ ] Trigger config and schema reloads together; determine the ordering.
      *Accept:* observed, cited to source.
- [ ] Terminate the listener's backend; watch reconnection and backoff.
      *Accept:* the backoff schedule observed, not just read.
- [ ] `NOTIFY` while the listener is down. *Accept:* delivered or lost —
      answered definitively, with the operational consequence written down.
- [ ] Stop PostgreSQL mid-request; observe status, `Retry-After`, and subsequent
      requests. *Accept:* cases in `probe/corpus/phase-10/`.
- [ ] Restart PostgreSQL; observe recovery without restarting PostgREST.
      *Accept:* recovery time measured.
- [ ] Send `SIGUSR1`, `SIGUSR2`, and `SIGTERM` (the last with a slow request in
      flight). *Accept:* each effect documented.
- [ ] Confirm a CORS preflight succeeds without a token. *Accept:* the middleware
      position explained.

## Catalogue

- [ ] `[delegable]` `docs/runtime/reference/reload-triggers.md` — scope ledger:
      every trigger (NOTIFY payloads, signals, admin endpoints), what it
      reloads, cited.
- [ ] `[delegable]` `docs/runtime/reference/appstate-fields.md` — scope ledger of
      every `AppState` field: type, what mutates it, when.

## Document

- [ ] `docs/runtime/explanation/reload-without-restart.md` — **sequence diagram
      mandatory**. **Not delegable.**
- [ ] `docs/runtime/explanation/state-and-recovery.md` — **state diagram
      mandatory**: healthy, degraded, recovering. **Not delegable.**
- [ ] `docs/runtime/explanation/why-the-listener-is-separate.md` — the dedicated
      connection, and what a dead listener means operationally.
- [ ] `docs/runtime/how-to/diagnose-a-stale-schema-cache.md` — from your listener
      experiments. Directly operationally useful.

## Ledger

- [ ] What does `AppState.hs` do that your docs do not cover?

## Contribution opportunity

- [ ] If notifications can be lost while the listener reconnects, that is worth a
      documentation note or an upstream discussion — operators need to know.
      *Accept:* an issue opened, or a written note on why not.

## Open questions

- [ ] What is the backoff schedule, and is it configurable?
- [ ] Does a failed schema-cache reload leave the old cache in place, or clear
      it?
- [ ] What does graceful shutdown wait for, and is there a timeout?
- [ ] Where is `Cache/Sieve.hs` actually used, and why did it need a custom
      eviction policy?
