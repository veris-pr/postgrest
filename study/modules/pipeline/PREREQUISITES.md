# PREREQUISITES — pipeline

The gate before Phase 1.

## Concept self-test

- [ ] You can read a Haskell type signature with a class constraint and say what
      it promises about the function. → [`../../READING.md`](../../READING.md)
      *Level 0*
- [ ] You can tell, from a type alone, whether a function can perform I/O and
      whether it can fail. → *Level 0*
- [ ] You can read an ADT with several constructors and say what choice it
      encodes — you will meet `ActionPlan` immediately. → *Level 0*
- [ ] You can follow function composition and point-free style well enough not to
      stall on a pipeline definition. → *Level 0*
- [ ] You can explain what middleware is in an HTTP server and how wrapping
      differs from sequencing. → *Level 2*
- [ ] You can explain the difference between 400, 404, 406, and 415 well enough
      to predict which one a server should send. → *Level 2*

## Working prerequisites

- [ ] **Phase 0 green.** `probe trace` works and shows SQL beside the response.
      Phase 1 is the first phase where the harness earns its keep.
- [ ] [`../../PREREQUISITES.md`](../../PREREQUISITES.md) taken honestly.
- [ ] You have read [`README.md`](README.md) and can name the three rejection
      points before opening `App.hs`.

## Not required yet

You do **not** need to understand parsing, planning, SQL generation,
transactions, or JWTs. This phase is deliberately shallow and wide. If you find
yourself needing depth in a stage to finish Phase 1, you have descended too far —
see [`HOWTO.md`](HOWTO.md) §2.
