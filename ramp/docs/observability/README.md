# Docs — Observability

Module guide: [../../modules/observability/README.md](../../modules/observability/README.md)
· Work order: [../../modules/observability/HOWTO.md](../../modules/observability/HOWTO.md)
· Phase: 11

**Ports:** `src/PostgREST/Observation.hs, Logger.hs, Logger/Apache.hs, Metrics.hs`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 11 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `watch-the-server-talk.md` | 11 | planned | Run at each log level and see what appears and disappears. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `trace-an-event-to-a-metric.md` | 11 | planned | Follow one observation from source to log line to metric value. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `observations.md` | 11 | planned | Scope ledger: all 38 observation constructors, their level, their sink, their port status. |
| `metrics.md` | 11 | planned | Scope ledger: every metric, its type and labels. |
| `log-formats.md` | 11 | planned | Log levels and the Apache format fields. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `one-vocabulary-two-sinks.md` | 11 | planned | Why every observable event is one value of one type, and what that makes possible that ad-hoc logging does not. |
| `what-to-log-and-what-to-count.md` | 11 | planned | The rule upstream follows for deciding whether something is a log line, a metric, or both. |
