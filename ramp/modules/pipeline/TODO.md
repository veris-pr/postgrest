# TODO — pipeline

Phase 1. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the
same commit.

**Not delegable** — this phase's output is your map of the system. See
[`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary).

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) — every box honestly checked
- [ ] Phase 0 green: `probe run corpus/phase-0/` and the four self-test verdicts

## Predict

- [ ] Answer the five questions in [`HOWTO.md`](HOWTO.md) §0 in a committed file,
      before reading `App.hs`
      — *accept:* committed with a timestamp earlier than any source-reading commit
- [ ] After reading, annotate which you got wrong and why
      — *accept:* at least one is marked wrong; if none are, you read first and
        predicted after

## Read

- [ ] [`App.hs`](../../../src/PostgREST/App.hs) twice: `run`, then
      `postgrest`/`postgrestResponse`
      — *accept:* the seven stages and their boundary types written down unaided
- [ ] [`Main.hs`](../../../main/Main.hs), [`Network.hs`](../../../src/PostgREST/Network.hs),
      [`Cors.hs`](../../../src/PostgREST/Cors.hs), [`Unix.hs`](../../../src/PostgREST/Unix.hs)
      — *accept:* you can say why `Main.hs` sets line buffering

## network.py

- [ ] `resolve_socket_to_address` + tests
      — *accept:* TCP and unix sockets both resolve; output matches upstream's
        format
- [ ] `escape_host_name`, `is_special_host_name` + tests
      — *accept:* `*`, `*4`, `!4`, `*6`, `!6` each handled as upstream does, one
        test per case

## The seven stages as typed stubs

- [ ] Seven functions in `app.py` with real signatures and `NotImplementedError`
      — *accept:* `mypy --strict pyrest/app.py` clean; the signatures name the
        boundary types from your reading
- [ ] `PgrstResponse` dataclass (status, headers, body)
      — *accept:* frozen; mirrors `Response.PgrstResponse`
- [ ] `ServerTiming` dataclass with the five timings
      — *accept:* fields match upstream's `ServerTiming`

## Minimal config

- [ ] `AppConfig` dataclass with only the fields needed to boot, each marked
      `TODO(phase 9)`
      — *accept:* fewer than 10 fields; a comment says why it is deliberately
        incomplete
- [ ] Every option you wanted but did not add is written into
      [`../config/TODO.md`](../config/TODO.md)
      — *accept:* nothing is lost, nothing sprawls into this phase

## The app

- [ ] ASGI app with `traceHeaderMiddleware` and `Cors.middleware` equivalents, in
      upstream's nesting order
      — *accept:* trace header present on a normal response **and** on a CORS
        preflight
- [ ] Config re-read per request, not closed over
      — *accept:* a comment cites [`App.hs:152`](../../../src/PostgREST/App.hs) and
        a test proves a changed config object is picked up on the next request
- [ ] Auth role captured before the error path
      — *accept:* a test makes a stage raise and asserts the role is still
        available for logging
- [ ] `NotImplementedError` becomes 501 naming the stage
      — *accept:* body names the stage; distinguishable from a 500
- [ ] `Vary: Accept, Prefer, Range` added only when absent
      — *accept:* a test with a pre-set `Vary` asserts no duplicate
- [ ] `Server: postgrest/<version>` overriding uvicorn's default
      — *accept:* matches the binary's header
- [ ] `Retry-After` added to 503 responses on the way out
      — *accept:* present on 503, absent otherwise

## Lifecycle

- [ ] TCP socket binding from config
- [ ] Unix domain socket binding with mode, including stale-socket-file handling
      — *accept:* starting twice in a row works; upstream's `doesPathExist` check
        is mirrored
- [ ] Graceful shutdown closing all sockets, including on exception
      — *accept:* 20 start/stop cycles leave no orphan processes and no socket
        files
- [ ] `pyrest/cli.py`: `run` only
      — *accept:* `postgrest --version` works; other subcommands are explicit
        `TODO(phase 9)`

## Cors

- [ ] Allowed headers and preflight matching [`Cors.hs`](../../../src/PostgREST/Cors.hs), not Starlette's defaults
      — *accept:* `probe run` PASS on a preflight and a simple request

## Verify

- [ ] `probe run corpus/phase-1/` — every case `NOT-IMPLEMENTED`, zero `ERROR`
- [ ] `probe run --all` still green for phase 0
- [ ] `ruff check` and `mypy --strict pyrest` clean

## Docs — the phase is open until these are done

- [ ] `explanation/seven-stages.md` — **diagram required**, `In PostgREST` section
- [ ] `explanation/config-is-re-read-per-request.md`
- [ ] `reference/stages.md` — ledger of all seven with port status
- [ ] `how-to/trace-one-request.md`
- [ ] `tutorials/serve-one-table.md` — tested from a clean checkout
- [ ] Upstream commit recorded at the top of [`README.md`](README.md)
