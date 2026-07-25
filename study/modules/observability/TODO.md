# TODO — observability

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] From ten phases of experience, list everything you think PostgREST can
      report, grouped. *Accept:* committed before reading. **Not delegable.**
- [ ] Predict the event count and what fraction become metrics.
      *Accept:* a number, then scored.

## Read

- [ ] Read [`Observation.hs`](../../../src/PostgREST/Observation.hs) — all 70
      lines, **before** any rendering code. *Accept:* every constructor grouped
      by source module and by the phase you studied it in.
- [ ] Note every constructor you cannot place. *Accept:* an explicit list — this
      is the study's gap detector, and it feeds Phase 12.
- [ ] Read [`Logger.hs`](../../../src/PostgREST/Logger.hs) and
      [`Logger/Apache.hs`](../../../src/PostgREST/Logger/Apache.hs).
      *Accept:* level gating explained; the access-line format stated exactly.
- [ ] Read [`Metrics.hs`](../../../src/PostgREST/Metrics.hs). *Accept:* every
      metric identified with its type (counter/gauge) and source observation.
- [ ] Read [`Admin.hs`](../../../src/PostgREST/Admin.hs). *Accept:* what `/live`
      and `/ready` each promise, cited.

## Probe

- [ ] Trace one request to its observation(s), log line(s), and metric delta.
      *Accept:* all three connected to one cause. **The core exercise.**
- [ ] Predict a log line exactly for a given request; verify byte for byte.
      *Accept:* matches, or the difference is explained.
- [ ] Vary the log level; confirm which observations go silent at each.
      *Accept:* a level-by-level table.
- [ ] Make `/live` and `/ready` disagree. *Accept:* the state reproduced from
      Phase 10 knowledge, and both answers explained.
- [ ] Trigger failure-only observations using Phase 10's breaking experiments —
      pool timeout, listener failure, schema-cache error. *Accept:* each observed
      at least once.
- [ ] Check whether scraping `/metrics` perturbs what it reports.
      *Accept:* answered.
- [ ] Check every metric label for unbounded cardinality. *Accept:* answered,
      with the operational implication noted.

## Catalogue

- [ ] `[delegable]` `docs/observability/reference/observations.md` — scope ledger:
      every constructor, its group, what it carries, what renders it, citation.
      *Accept:* all ~40 present; none omitted.
- [ ] `[delegable]` `docs/observability/reference/metrics.md` — scope ledger:
      every metric, its type, its source observation — **and** the observations
      that do *not* become metrics, marked as such. *Accept:* the absences are
      listed, not silently skipped.
- [ ] `[delegable]` `docs/observability/reference/log-lines.md` — scope ledger of
      log-line formats and level gating.

## Document

- [ ] `docs/observability/explanation/one-event-many-renderings.md` — the design,
      what it buys, what it costs, and **your judgement**, with a specific place
      where scattered logging would have gone wrong here. **Not delegable.**
- [ ] `docs/observability/explanation/live-versus-ready.md` — what each promises
      and what an orchestrator should do with each.
- [ ] `docs/observability/how-to/read-postgrest-logs.md` — operationally useful,
      and a plausible contribution.

## Final ledger — the study's last step

- [ ] List every `Observation` constructor you could not place in a module.
      *Accept:* each becomes either a short investigation or a Phase 12 starting
      point.
- [ ] Re-run **every** phase's probe corpus. *Accept:* no new `DIVERGENT` from a
      case that used to pass; anything new means upstream moved, and that diff is
      worth reading.
- [ ] Re-sync the "In PostgREST" sections of all explanation docs against current
      `HEAD`. *Accept:* every doc footer records the commit it was synced at.
- [ ] Write the study retrospective: which predictions were most wrong, and what
      mistaken model produced them? *Accept:* honest, and specific enough to be
      useful to someone else starting this.

## Contribution opportunity

- [ ] An observation that produces no metric may be a gap worth raising. *Accept:*
      an upstream discussion opened, or a written note on why not.
- [ ] A log-reading guide is the kind of operational documentation projects
      rarely have. *Accept:* an issue or PR, or a note.

## Open questions

- [ ] Is `ObservationHandler` swappable at runtime, or fixed at startup?
- [ ] What is the cost of the indirection on a hot path — is `QueryObs`
      constructed even when the log level would discard it?
- [ ] Why do some observations carry rich payloads and others none?
