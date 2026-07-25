# HOWTO — observability

Phase 11, the last build phase. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Largely delegable: the observation union, the collectors, and the Apache formatter are
mechanical. The log-versus-metric rule is not — extracting it is the phase's insight.

---

## 0. Predict

1. Before reading `Observation.hs`: how many distinct things do you think this server says
   about itself? Write a number.
2. What decides whether something is a log line, a metric, or both?
3. Why might events always be produced but only sometimes emitted?

Question 1 is calibration again, as in phase 7. Question 2 is the phase's content.

## 1. Read all 38 constructors, and count them

```bash
grep -c '^  | [A-Z]' ../../src/PostgREST/Observation.hs
```

Read every one, and for each write down: what produces it, log or metric or both, and at
what level.

*This table is the phase's deliverable.* It becomes `reference/observations.md`, and it is
also an unusually good map of the whole server — you will recognise events from every
phase you have built.

*Verify:* the count matches [`README.md`](README.md)'s 38; if not, upstream has moved and
the README is updated.

## 2. `observation.py`

All 38 as a frozen-dataclass union. Mechanical and delegable.

*Verify:* `match` over the union is exhaustive under mypy — which is exactly the property
that makes the logger and the metrics collector provably complete.

## 3. Extract the log-versus-metric rule

Before writing either sink. Go through your §1 table and state the rule upstream follows in
one or two sentences.

*Gotcha:* do not skip to implementing. The rule is the phase's actual insight, and having
it explicit is what lets you defend a choice for the port's own future events.

## 4. `apache.py`

Apache common and combined formats. Exact field order, and `-` for absent values.

*Verify:* a line-for-line comparison against the binary's output for the same request.

## 5. `logger.py`

Observation → line, filtered **at the sink** by configured level.

*Gotcha:* filter at the sink, not the source. Filtering at the source makes metrics depend
on the log level, which is a subtle and annoying bug.

*Verify:* run at each level and diff against the binary. Extend `probe/normalize.py` for
timestamps rather than special-casing.

## 6. `metrics.py`

Prometheus collectors: pool, schema cache, JWT cache.

*Gotcha:* metric names and labels are the contract — a renamed metric breaks dashboards.
Match them exactly.

*Gotcha:* some pool metrics depend on `asyncpg` internals you may not reach. Record what is
unavailable in the ledger as `out of scope` with the reason; do not invent a plausible
substitute.

*Verify:* `/metrics` on the admin socket, compared name-by-name against the binary's.

## 7. Wire the observer through

Replace every deferred observation point from phases 2, 6, 8, and 10 with a real call.

*Verify:* `grep -rn 'TODO(phase 11)'` returns nothing, and `probe run --all` is green.

## 8. Make `Server-Timing` real

Phase 7 made the header appear. Now the five numbers mean something.

*Verify:* the values are plausible and the metrics present, with values normalized away in
comparison.

## 9. Trace one event end to end — the milestone

Pick one observation. Follow it from the source line that produces it, to the log line, to
the metric value. Write it up.

*Verify:* `how-to/trace-an-event-to-a-metric.md` does this concretely for a real event.

## 10. Documentation, and the final ledger sweep

- `explanation/one-vocabulary-two-sinks.md`
- `explanation/what-to-log-and-what-to-count.md` — the rule from §3
- `reference/observations.md` — all 38
- `reference/metrics.md` — ledger
- `reference/log-formats.md`
- `how-to/trace-an-event-to-a-metric.md`
- `tutorials/watch-the-server-talk.md`

Then, because this is the last build phase: **sweep every ledger in the project.** Anything
still `planned` is now either done or `out of scope` with a reason. A `planned (phase N)`
row with no remaining phase N is the one dishonest state the scaffold can end in.

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 11:

- all 38 observations in the ledger with level, sink, and status
- log lines match at each level after normalization
- metric names and labels match the binary's `/metrics`
- `Server-Timing` present with real values
- **every ledger in the project resolved — nothing `planned` with no phase left**

## Gotchas worth a day each

**Extract the rule before implementing.** The mechanical work here is easy and the insight
is the point. Implementing first means you finish the phase without having learned what it
had to teach.

**Filter at the sink.** Source-side filtering couples metrics to the log level.

**Do not invent metrics you cannot compute.** `asyncpg` will not expose everything
`hasql-pool` does. `out of scope` with a reason is honest; a plausible substitute is not.

**The final ledger sweep is not optional.** Twelve phases of `planned (phase N)` rows have
accumulated, and the project's central promise — no silent gaps — is either kept here or
broken retroactively everywhere.
