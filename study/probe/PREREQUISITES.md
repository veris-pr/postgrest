# PREREQUISITES — probe

The gate before Phase 0. Take it before writing any harness code.

## Concept self-test

- [ ] You can explain what differential testing is and why having a reference
      implementation changes what tests are worth writing.
      → [`../READING.md`](../READING.md) *Level 6*
- [ ] You can explain why a **falsifiable written prediction** measures
      understanding and a feeling of comprehension does not. → *Level 6*
- [ ] You can explain why a bug in a normalization function is more dangerous
      than a bug in the system under test. → *Level 6*
- [ ] You can explain what `log_statement = all` does, and what it does *not*
      show you about parameter values. → *Level 1*
- [ ] You can explain what a prepared statement is and why reusing one would make
      SQL disappear from a log trace. → *Level 1*
- [ ] You can explain why a connection pool makes log correlation hard, and why
      the right fix is removing the concurrency rather than solving the
      correlation. → *Level 1*
- [ ] You can state the difference between "the server behaved differently" and
      "my instrument reported differently", and how you would tell them apart.
      → *Level 6*

## Working prerequisites

- [ ] [`../PREREQUISITES.md`](../PREREQUISITES.md) — the project-wide gate,
      taken and honest.
- [ ] Docker and Compose working; you can exec into a service.
- [ ] `psql` access to the dev database.
- [ ] You have read [`README.md`](README.md) and can name the five verdicts and
      say which one you are hoping for.

## The uncomfortable one

- [ ] You are willing to write down predictions you expect to be wrong, commit
      them, and be scored against them — repeatedly, for twelve phases.

  This is the load-bearing prerequisite. Everything else here is learnable in an
  afternoon. If writing falsifiable predictions feels bad enough to avoid, the
  avoidance will show up as reading-the-source-first, the verdicts will all be
  `PASS`, and the study will stop measuring anything while still feeling
  productive. That failure mode is silent, which is what makes it worth naming
  before you start.
