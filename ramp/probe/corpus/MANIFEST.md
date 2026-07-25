# MANIFEST — scope ledger for cases derived from upstream's suites

Every case in this corpus that was derived from a PostgREST test gets a row here.
Cases you invented yourself do not need one.

The ledger exists so that "how much of upstream's suite do we actually cover" has
an answer other than a guess, and so that the line between behaviour and mechanics
stays visible rather than being redrawn quietly whenever it is inconvenient.

---

## The rule

**Only behavioural intent may be ported. Never implementation mechanics.**

| May port | May not port |
|---|---|
| "GET with `?select=id` returns only `id`" | "the `ReadPlan` tree has three nodes" |
| "an ambiguous embed returns 300 with a hint listing candidates" | "`Plan.hs` calls `resolveOrError` twice" |
| "an expired JWT returns 401 with `PGRST301`" | "the JWT cache is a `stm-hamt`" |
| "`Prefer: count=exact` sets `Content-Range` to the total" | "counting uses a window function" |

The reason is doctrine, not fastidiousness: internals-similarity is **advisory**
([`../../README.md`](../../README.md), parity tiers). A ported mechanics test turns
an advisory signal into a hard gate, and then the port is pinned to upstream's
internal structure — which is the one thing this project explicitly does not
promise.

When a test mixes both, port the behavioural assertion and record the dropped part
in the Notes column. That is a normal outcome, not a compromise.

---

## Ported from [`test/io/`](../../../test/io/)

Upstream's black-box suite is Python, 3,475 lines, 123 test functions, and it runs
**unchanged** against the port via the console script — so cases here are almost
never *ported*. Add a row only when you extract a case into the corpus for
independent reasons: to trace its SQL, to minimize a divergence, or to pin it
before its phase.

| Corpus case | From | Phase | Why extracted | Notes |
|---|---|---|---|---|
| _(none yet)_ | | | | |

## Ported from [`test/spec/`](../../../test/spec/)

15,486 lines of Haskell, 1,264 examples, not runnable against the port. This is
where real porting happens, and every row is a judgement call about the rule above.

| Corpus case or test | From (file · example) | Phase | Behaviour asserted | Mechanics dropped |
|---|---|---|---|---|
| _(none yet)_ | | | | |

## Deliberately not ported

Record refusals too. A test absent from both tables above is ambiguous — was it
considered and rejected, or never seen? This table removes the ambiguity.

| From | Why not |
|---|---|
| _(none yet)_ | |

---

## Coverage against upstream

Update at each phase boundary. Rough numbers are fine; the point is the trend and
whether it is honest.

| Suite | Total | Runs against port | Ported | Not applicable |
|---|---|---|---|---|
| [`test/io/`](../../../test/io/) | 123 test functions | 0 | — | — |
| [`test/spec/`](../../../test/spec/) | 1,264 examples | 0 (cannot) | 0 | — |
| [`test/observability/`](../../../test/observability/) | — | 0 (cannot) | 0 | phase 11 |
| [`test/doc/`](../../../test/doc/) | doctests | 0 (cannot) | 0 | Haskell doctests; not applicable |
| [`test/load/`](../../../test/load/), [`test/memory/`](../../../test/memory/), [`test/pgbench/`](../../../test/pgbench/) | — | — | 0 | performance is out of scope |

## Quarantine

Oracle disagreements live in [`quarantine/`](quarantine/README.md) and are not
counted above. They are not port bugs; they are findings about upstream, and
several of them are your first contribution.
