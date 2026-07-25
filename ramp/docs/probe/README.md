# Docs — probe (the verification harness)

Harness design: [../../probe/README.md](../../probe/README.md)
· Work order: [../../probe/HOWTO.md](../../probe/HOWTO.md)
· Phase: 0

**Ports:** `test/io/` — its launching and fixture approach, not its assertions.

Docs are a phase deliverable — **phase 0 is not done while any doc below is still
`planned`.** The harness is the instrument every later phase trusts, so the doc
explaining how to trust it is not optional.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `run-your-first-comparison.md` | 0 | planned | From a clean checkout to one case comparing the real binary against the stubbed port. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `add-a-case.md` | 0 | planned | Add a corpus case, including why `expected:` is recorded from an oracle and never written by hand. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `verdicts.md` | 0 | planned | Scope ledger: all five verdicts, their exit codes, and the rule for choosing between them. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `predict-then-check.md` | 0 | planned | Why a written-down prediction precedes reading the source, and why a wrong one is the artifact rather than a mistake. |
