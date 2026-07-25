# PREREQUISITES — runtime

The gate before Phase 10.

## Concept self-test

- [ ] You can explain `LISTEN`/`NOTIFY` — including that a notification is
      delivered only to currently-connected listeners.
      → [`../../READING.md`](../../READING.md) *Level 1*
- [ ] You can explain why a `LISTEN` connection cannot be shared with a request
      pool. → *Level 1*
- [ ] You can explain what a connection pool does and what happens when the
      database becomes unreachable. → *Level 1*
- [ ] You can explain exponential backoff and why bounded retry matters.
      → *Level 8*
- [ ] You can explain debouncing and how it differs from throttling. → *Level 8*
- [ ] You can explain the difference between a liveness and a readiness check,
      and why a system needs both. → *Level 8*
- [ ] You can explain Unix signals — `SIGTERM`, `SIGINT`, `SIGUSR1`, `SIGUSR2` —
      and what graceful shutdown means. → *Level 8*
- [ ] You can read an `IORef` and explain why replacing a whole immutable value
      avoids the races that mutating one in place would create. → *Level 0*
- [ ] You can explain what CORS preflight is and why it must precede
      authentication. → *Level 2*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phase 2 green.** The thing being reloaded is the schema cache.
- [ ] **Phase 9 green.** You know which options are reloadable; this phase is the
      machinery that makes that true.
- [ ] **A disposable database.** The experiments include killing PostgreSQL and
      terminating backends. Do not run them against anything you care about.
- [ ] Container access for signals — signal behaviour differs by platform, and
      the container is what matches production.

## Read first

- [ ] [`README.md`](README.md) — especially the `AppState` record and the
      correction that `Cache/Sieve.hs` is a cache *algorithm*, not HTTP caching.
- [ ] Your own
      [`../../docs/config/explanation/reloadable-vs-restart.md`](../../docs/config/explanation/reloadable-vs-restart.md).

## Note

This is the most experimental phase in the study — most of the learning comes
from breaking things and watching recovery, not from reading. Budget time for
experiments rather than for pages, and keep the logs open the whole time: this is
the phase where the log output stops being noise and starts being the primary
observation channel, which is a useful transition into Phase 11.
