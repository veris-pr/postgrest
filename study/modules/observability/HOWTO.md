# HOWTO — study observability

Phase 11, the last study phase. Deliverable: **one request traced from event to
log line to metric**, plus a judgement on the design.

---

## 1. Predict the observation vocabulary

Before reading. From ten phases of experience, list everything you think
PostgREST can report. Group them.

Then predict: how many distinct events? What fraction become metrics?

**Commit before reading.** Comparing your list to
[`Observation.hs:26`](../../../src/PostgREST/Observation.hs) is a genuine test of
whether the previous ten phases stuck — the constructors map almost one-to-one
onto the modules you studied.

---

## 2. Read `Observation.hs` — all 70 lines, first

**Verify:** you can group every constructor by the module it comes from, and
name the phase in which you studied that module.

**Gotcha:** any constructor you cannot place is a gap in the study. Note it —
this is the most useful gap-detector available at the end.

---

## 3. Trace one request through all three renderings

The core exercise.

1. Make one request.
2. Find its `Observation` — which constructors fired?
3. Find its log line(s).
4. Find its effect on `/metrics` (diff before and after).

**Verify:** you can connect all three to the same cause.

---

## 4. Read `Logger.hs` and `Logger/Apache.hs`

307 lines. Level gating, and the access-line format.

**Verify:** you can predict the exact log line for a given request, and predict
which observations are silent at each log level.

**Gotcha:** the Apache format is asserted byte-for-byte upstream. Operators parse
these lines; that is why format is a contract.

---

## 5. Read `Metrics.hs` and catalogue the subset

**Verify:** for every observation, you can say whether it becomes a metric — and
for those that do not, whether that looks deliberate.

**Gotcha:** this is the phase's most interesting question. A metric that does not
exist is a decision about what operators need. Some absences are clearly
deliberate; some may be worth an upstream discussion.

---

## 6. Read `Admin.hs` and probe the health endpoints

68 lines. `/live`, `/ready`, and the reload endpoints.

Make them disagree: get the server into a state where it is alive but not ready
(you know how from Phase 10 — an unloaded or failed schema cache).

**Verify:** you can explain what each endpoint promises, and what an orchestrator
should do with each.

---

## 7. Judge the design

The phase's real deliverable. Write down: what does the observation indirection
buy, what does it cost, and would you use it in your own system?

**Verify:** the argument is specific — naming a place where scattered logging
would have gone wrong here, not a generic case for structured logging.

---

## 8. Document

- `one-event-many-renderings.md` — the design and your judgement of it.
- `observations.md` — scope ledger of every constructor, grouped, with what
  renders it.
- `metrics.md` — scope ledger of every metric, and the observations that do *not*
  become metrics.

---

## Done when

- You explain why `Observation.hs` exists separately and what it buys.
- You place every constructor in the module it comes from.
- You trace one request to its event, log line, and metric.
- You predict a log line exactly, and predict level gating.
- You have made `/live` and `/ready` disagree, and can explain both.
- Your design judgement is written, and specific.

---

## Gotchas

- **Log format is a contract.** Do not treat differences as cosmetic.
- **Metrics have cardinality limits** — note whether any label could take
  unbounded values, and what that would mean.
- **`/metrics` itself may be observable.** Check whether scraping perturbs what
  it reports.
- **Some observations only fire on failure.** You will need Phase 10's breaking
  experiments to see the interesting half of this vocabulary.
- **This is the last study phase.** Any constructor you cannot place belongs in
  the final ledger, and it is a legitimate input to Phase 12 — an unexplained
  event is a good first thing to go read about with contribution in mind.
