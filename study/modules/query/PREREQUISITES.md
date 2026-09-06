# PREREQUISITES — query

The gate before Phase 5, the hardest phase in the study. Take it seriously; a red
box here becomes a week.

## Concept self-test

- [ ] You can draw the plan tree for a 3-level embedded request from memory.
      → your own
      [`../../docs/plan/explanation/the-embedding-tree.md`](../../docs/plan/explanation/the-embedding-tree.md)
- [ ] You can explain `CoercibleField` and what each of its transforms does.
      → your own
      [`../../docs/plan/explanation/coercion.md`](../../docs/plan/explanation/coercion.md)
- [ ] You can write a `LATERAL` join by hand and explain what it can do that a
      plain join cannot. → [`../../READING.md`](../../READING.md) *Level 1*
- [ ] You can write a query using `json_agg` producing nested JSON, by hand.
      → *Level 1*
- [ ] You can explain a CTE, and what `WITH` changes about evaluation.
      → *Level 1*
- [ ] You can explain SQL injection precisely — which positions are
      parameterizable and which are not, and why. → *Level 4*
- [ ] You can explain why identifiers must be escaped rather than bound, and what
      a correct escaping rule looks like. → *Level 4*
- [ ] You can read the PostgreSQL extended-query protocol description well enough
      to say what `$1` means on the wire. → *Level 4*
- [ ] You can read a recursive Haskell function over a `Tree` and follow the
      accumulation. → *Level 0*

## Working prerequisites

- [ ] **Phase 0 green**, with SQL tracing working reliably and prepared
      statements disabled in the probe config.
- [ ] **Phase 2 green.** Join conditions come from resolved relationships.
- [ ] **Phase 3 green.** Operators reach here as parsed values.
- [ ] **Phase 4 green.** Non-negotiable. This module consumes the plan tree; if
      you cannot draw the tree, you cannot read the walker.

## Read first

- [ ] [`README.md`](README.md) — especially the two-positions table and the
      `pgrst_source` note.
- [ ] Your own `the-embedding-tree.md` and `coercion.md`. Re-read both. Every
      cast in the generated SQL was decided in Phase 4, and this is where that
      investment is collected.

## A note on the security material

You will read code where a mistake would be a serious vulnerability. That is
worth approaching carefully but not nervously: the point is to understand *why
the design is sound*, which is a far more transferable skill than finding a hole
in it. If you do find something you believe is real, [`HOWTO.md`](HOWTO.md) §5
says what to do — the project's disclosure process, not a public issue and not a
published proof of concept.
