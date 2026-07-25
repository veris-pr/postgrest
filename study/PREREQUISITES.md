# PREREQUISITES — project-wide entry gate

Take this once, before Phase 0. Each module has a narrower gate in
`modules/<module>/PREREQUISITES.md`; this covers what the whole study assumes.

**How to take it.** Each box is "you can explain or do this **unaided** — no tab
open, no search". Tick honestly. Every box points at the
[`READING.md`](READING.md) level that teaches it.

This is not a barrier to entry. It is a routing table: it tells you which level
of the curriculum to open first.

---

## Reading Haskell

You will not write Haskell. You will read about 12,000 lines of it.

- [ ] You can read an ADT definition and enumerate its constructors and what
      each carries. → *Level 0*
- [ ] You can follow a pattern match, including nested patterns and guards.
      → *Level 0*
- [ ] You can read `Maybe`, `Either`, and record syntax including record update.
      → *Level 0*
- [ ] You can follow a `do` block and say what sequences and what
      short-circuits. → *Level 0*
- [ ] You do not stall on `<$>`, `<*>`, `>>=`, `.`, `$`, or point-free style.
      → *Level 0*
- [ ] You can read a type signature with a class constraint and say what it
      promises. → *Level 0*
- [ ] You can recognize a lens expression (`^?`, `preview`, `key`) and say
      roughly what it extracts. → *Level 0*
- [ ] You can recognize a monad-transformer stack (`ExceptT`, `WriterT`) and say
      what each layer adds. → *Level 0*

## PostgreSQL

- [ ] You can write a non-trivial join and a `LATERAL` subquery. → *Level 1*
- [ ] You know what `pg_catalog` is and have queried it directly. → *Level 1*
- [ ] You can explain roles, `SET ROLE`, and `SET LOCAL` inside a transaction.
      → *Level 1*
- [ ] You can explain row-level security and how a policy reads a session
      setting. → *Level 1*
- [ ] You know what a GUC is and how `set_config` differs from `SET`. → *Level 1*
- [ ] You can explain `json_agg` and why it is the natural shape for nested API
      responses. → *Level 1*
- [ ] You can read a `psql` `\d+` output and say what it implies about the
      catalog rows behind it. → *Level 1*

## HTTP

- [ ] You can explain content negotiation via `Accept` and when a server returns
      406. → *Level 2*
- [ ] You can explain `Range`, 206, and 416 without looking them up. → *Level 2*
- [ ] You know the difference between 401 and 403, and between 400 and 422, well
      enough to argue about it. → *Level 2*

## Security

- [ ] You can explain SQL injection precisely — not "user input in SQL" but
      *which* positions are parameterizable and which are not. → *Level 4*
- [ ] You know why identifiers cannot be parameterized and what must happen
      instead. → *Level 4*
- [ ] You can describe at least two JWT attacks (`alg: none`, algorithm
      confusion) and what defends against them. → *Level 5*

## Method

- [ ] You can write a falsifiable prediction about a system's behaviour —
      specific enough that a machine can mark it wrong. → *Level 6*
- [ ] You can explain why differential testing beats example-based testing when a
      reference implementation exists. → *Level 6*
- [ ] You are willing to be wrong in writing, repeatedly. **This is the actual
      prerequisite for this study.** The method is built on producing wrong
      predictions on purpose; if that is uncomfortable, the discomfort will
      quietly turn into reading-the-source-first, and the study stops measuring
      anything.

## Tooling

- [ ] Docker and Docker Compose work, and you can exec into a running service.
- [ ] You have `psql` access to the dev database and can load a fixture.
- [ ] You can navigate an unfamiliar codebase with `grep`/`rg` — find every call
      site of a function across 57 files. → *Level 8*
- [ ] You can read `git log -p` on a single file and reconstruct why it changed.
      → *Level 8*

## This study specifically

- [ ] You have read [`ramp/README.md`](README.md) and can name the seven pipeline
      stages and the three rejection points.
- [ ] You have read [`ramp/PLAN.md §1`](PLAN.md) and can recite the study loop —
      especially *why prediction comes before reading*.
- [ ] You can state what each of the five probe verdicts means, and which one is
      the valuable outcome.
- [ ] You can run the quickstart in [`README.md`](README.md) end to end and get a
      response out of a running PostgREST.

---

## Working prerequisites

Nothing yet — Phase 0 depends only on this gate. From Phase 1 onward, each
module's `PREREQUISITES.md` names the earlier phases that must be **green**, not
merely started. Phase 2 (SchemaCache) in particular is load-bearing for phases 4
and 5; skimming it is the most expensive shortcut available in this plan.

---

## If most boxes are red

That is a normal starting state and the curriculum is built for it. Open
[`READING.md`](READING.md) at Level 0 and Level 1, work those two, and re-take
this gate. Those two alone will flip most of this page; the rest is paced against
phases you have not reached yet.
