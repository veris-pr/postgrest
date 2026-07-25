# PREREQUISITES — project-wide entry gate

Take this before phase 0. Each box is a claim about what you can do *unaided* —
no notes, no searching, explained out loud to nobody. Each points at the
[`READING.md`](READING.md) level that teaches it.

This gate is deliberately short. Most of what you need is taught *during* the
build, at the phase that makes it concrete. What is listed here is only what has
no natural phase to teach it in — the things whose absence would make phase 0
itself impossible.

Per-module gates live in `modules/<module>/PREREQUISITES.md` and are taken
immediately before that module's phase opens.

---

## Python

- [ ] You can write a `frozen=True` dataclass and consume a union of them with
      `match`, and say why that is the analog chosen for Haskell's algebraic data
      types. → [level 0](READING.md#level-0--the-python-you-will-lean-on)
- [ ] You can explain what `await` yields control to, and why one blocking call in
      an async function stalls the whole server. → level 0
- [ ] You can write a `pytest` fixture with teardown, and parametrize a test.
      → [level 9](READING.md#level-9--testing-culture)
- [ ] You can launch a subprocess, wait for it to become reachable on a port, and
      terminate it reliably — including when it has already died.
      → level 0, and read [`test/io/postgrest.py`](../test/io/postgrest.py)

## Postgres, at user level

Deeper Postgres knowledge is level 2 and phase 2. This is the floor below which
phase 0 cannot start.

- [ ] You can start a Postgres instance, connect with `psql`, create a schema, a
      table, and a function. → [level 2](READING.md#level-2--postgres-as-a-system-not-an-interface)
- [ ] You can write a `SELECT` with a join and an aggregate without looking up
      syntax. → level 2
- [ ] You can explain what a transaction is and what `ROLLBACK` does. → level 2
- [ ] You know how to turn on statement logging (`log_statement`,
      `log_line_prefix`) and find the log file. **Phase 0 depends on this**;
      `probe trace` reads those logs. → level 2

## Reading Haskell

You do not need to write any. You do need to be able to read the target, and
phase 1 is where that skill gets built — but starting from absolute zero makes
phase 1 twice as long, so spend a few days here first.

- [ ] You have finished chapters 1–4 of Hutton, or the equivalent CIS 194
      assignments. → [level 1](READING.md#level-1--reading-haskell)
- [ ] You can read a `data` declaration with several constructors and say what
      values it can hold. → level 1
- [ ] You can read a type signature with a constraint and a higher-order argument
      (`(a -> b) -> f a -> f b`) and say what it does. → level 1
- [ ] You know that upstream sets `NoImplicitPrelude` and imports `Protolude`, so
      the functions in scope are not the standard `Prelude`'s — and you have
      looked at `protolude`'s module list once. → level 1
- [ ] **Self-test:** open [`RangeQuery.hs`](../src/PostgREST/RangeQuery.hs) (121
      lines, pure) and narrate what it does. If you cannot, you are not ready for
      phase 1; do another week of level 1. This is the cheapest possible place to
      find that out.

## HTTP

- [ ] You can name what 200, 201, 204, 206, 300, 400, 401, 403, 404, 406, 409,
      416, 500, and 503 mean, and PostgREST returns every one of them.
      → [level 6](READING.md#level-6--http-as-a-contract)
- [ ] You can read a raw request and response including headers, and construct one
      by hand with `curl`. → level 6

## Tooling

- [ ] `git` beyond commit: rebase, interactive-free fixups, reading a diff
      critically. Upstream requires rebased, self-contained commits
      ([`CONTRIBUTING.md`](../CONTRIBUTING.md)), so this is not optional by
      phase 12.
- [ ] You can install and enter this repo's Nix shell, and run
      `nix-shell --run postgrest-test-io` successfully. **This is the hard
      prerequisite for phase 0** — without a working real binary there is no
      oracle and no project. → [`nix/README.md`](../nix/README.md)

## Understanding what you are doing

- [ ] You can state the difference between a test that asserts *behaviour* and one
      that asserts *implementation*, and why only the first kind may be ported
      from [`test/spec/`](../test/spec/).
      → [level 9](READING.md#level-9--testing-culture)
- [ ] You have read [`README.md`](README.md)'s doctrine section and can say what
      "parity is tiered" commits you to, and what it explicitly does not.
- [ ] You have read [`PLAN.md`](PLAN.md) §8 and
      [`../CONTRIBUTING.md`](../CONTRIBUTING.md)'s AI policy, and you know exactly
      which artifacts in this project may be AI-assisted and which may not.

---

## Working prerequisites

Nothing — this is the root gate. Later gates list the phases that must be green
before them.

## If several boxes are unchecked

Do not start phase 0 and read alongside it; the two compete and reading loses.
Spend the time on the unchecked levels first. The most common expensive mistake
here is skipping the Haskell floor: every phase from 1 onward begins with reading
upstream source, and doing that at one line per minute makes the whole project
feel like a slog when it is actually a fixed, one-time cost you declined to pay
up front.
