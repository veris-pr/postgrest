# HOWTO — study the runtime

Phase 10. The experiments here involve breaking things — killing the database,
flooding notifications, sending signals — and are the most fun in the study.

---

## 1. Predict the reload and failure behaviour

Before reading:

1. `NOTIFY pgrst, 'reload schema'` — how long until a new table is queryable?
2. Ten notifications in one second — how many reloads?
3. Both a config reload and a schema reload are triggered — which happens first,
   and does the order matter?
4. Kill PostgreSQL mid-request — what status does the client get? What happens to
   the next request? What happens when PostgreSQL returns?
5. Send `SIGTERM` while a slow request is in flight — what does the client see?
6. `NOTIFY` while the listener is reconnecting — is the notification lost?

**Commit before reading.** Question 6 is the one most people get wrong, and the
answer has a real operational consequence.

---

## 2. Read `AppState.hs`

432 lines. Focus on the record and on `schemaCacheLoader`.

**Verify:** you can explain why every field is mutable — what changes it, and
when.

**Gotcha:** `stateSchemaCache :: IORef (Maybe SchemaCache)`. Find every place the
`Nothing` case matters. It is more than you expect, and it is the whole
readiness story.

---

## 3. Read `Debounce.hs` — all 19 lines

An `MVar` as a one-slot mailbox.

**Verify:** you can explain why a burst of a hundred notifications produces one
reload, from the code, in two sentences.

---

## 4. Read `Listener.hs` and break the listener

1. Read it: the dedicated connection, the backoff, `stateIsListenerOn`.
2. Kill the listener's connection (from `psql`:
   `pg_terminate_backend` on the LISTEN backend).
3. Watch reconnection and backoff in the logs.
4. `NOTIFY` during the gap. Was it delivered?

**Verify:** you can state what happens to notifications sent while the listener
is down, and what that means for operating PostgREST.

**Gotcha:** this is the operationally important answer in the whole phase. A
missed reload means a stale schema cache, silently.

---

## 5. Test the debouncer empirically

Flood a hundred `NOTIFY`s. Count actual reloads via the logs or metrics.

**Verify:** the count matches your prediction, or you can explain why not.

---

## 6. Kill the database

1. Start a slow request.
2. Stop the PostgreSQL container.
3. Observe the response, and the next few requests — status and `Retry-After`.
4. Restart PostgreSQL. Observe recovery without restarting PostgREST.

**Verify:** you can draw the state machine — healthy, degraded, recovering — and
say what an operator would see at each stage.

---

## 7. Send signals

`SIGUSR1`, `SIGUSR2`, `SIGTERM` — the last one with a request in flight.

**Verify:** you can explain what graceful shutdown waits for and what it does not.

---

## 8. Read the small modules

`Unix.hs`, `Network.hs`, `Cors.hs`, `Version.hs`, `TimeIt.hs`, `Client.hs` — 325
lines together. `Cache/Sieve.hs` (218) is dense and self-contained; read it as an
algorithm, and note where it is actually used.

**Verify (CORS):** you can say where CORS sits relative to authentication and why
a preflight needs no token.

---

## 9. Document

- `reload-without-restart.md` — **sequence diagram mandatory**.
- `state-and-recovery.md` — **state diagram mandatory**.
- `reload-triggers.md` — scope ledger of every trigger and what it reloads.

---

## Done when

- You explain the debouncer and predict its behaviour on a burst.
- You explain why config reloads before schema (or discover it does not, and
  explain what actually happens).
- You predict the recovery sequence after a database restart, and are right.
- You can state what happens to `NOTIFY` while the listener is down.
- Both diagrams are drawn and match the code.

---

## Gotchas

- **Use a disposable database** for the kill experiments, not one holding
  anything you want.
- **Backoff makes recovery slow on purpose.** Do not conclude it is broken after
  five seconds; read the backoff schedule first.
- **Signal handling differs on macOS and Linux.** Test in the container, where
  the behaviour matches production.
- **`Cache/Sieve.hs` uses GADTs and STM.** If it stalls you, it is self-contained
  — note where it is used and move on; it is not on the critical path for
  understanding PostgREST.
- **`/ready` and `/liveness` mean different things.** Get the distinction right
  before Phase 11.
