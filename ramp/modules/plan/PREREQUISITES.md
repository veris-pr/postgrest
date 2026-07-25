# PREREQUISITES — plan (phase 4)

Unaided, before phase 4 opens.

---

## Working prerequisites

- [ ] **Phase 3 green.** Operator ledger complete with statuses; parse errors match
      the binary's PGRST code *and* message; both apirequest explanation docs written.
- [ ] **Phase 2 solid.** This is the phase where approximate cardinality inference or
      routine metadata surfaces as an inexplicable planner bug. If phase 2's
      relationship tests were thin, strengthen them *before* opening this phase.
- [ ] `probe run --all` green for phases 0–3.
- [ ] Your fixture schema contains two FKs to the same table, a join table, and a
      self-referential FK.

## Relational modelling

- [ ] You can explain, for any two related tables, which direction is many-to-one and
      which is one-to-many, and why the *response shape* differs between them.
      → [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
- [ ] You can name a schema where an embed by name is genuinely ambiguous, and say
      what a server should do about it — **before** reading upstream's answer.
- [ ] You can explain what a self-referential relationship is and why traversal must
      terminate.

## Trees and resolution

- [ ] You can explain the difference between a parse tree and a resolved AST, and name
      one thing that can only be decided after resolution.
      → [level 3](../../READING.md#level-3--parsers-and-grammars), Nystrom ch 5
- [ ] You can walk a tree recursively and accumulate a result, and say where the base
      case is.
- [ ] You can explain type coercion — why a string from a query parameter must become
      a typed value before it can be compared to a column.

## HTTP

- [ ] You can explain content negotiation: `Accept`, quality values, and when a server
      must return 406. → [level 6](../../READING.md#level-6--http-as-a-contract)
- [ ] You can explain what **300 Multiple Choices** means and why it is the right
      status for an ambiguous embed rather than 400. → level 6

## Reading Haskell

- [ ] You can read a 1,000-line Haskell module in passes without needing to
      understand every line on the first one.
      → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read a recursive function over a tree type. → level 1
- [ ] You can read `Either`-returning code that short-circuits on the first error, and
      say where the error escapes to. → level 1

## Concepts specific to this module

- [ ] You can answer, unaided: **what must be known about a field before SQL can be
      generated for a filter on it?** This is the phase in one sentence.
- [ ] You can explain why negotiation cannot happen in phase 3.
- [ ] You can explain why building the embedding tree separately from generating SQL
      makes arbitrary nesting tractable — and what goes wrong if they are merged.

## Scaffold docs you must have read

- [ ] `docs/apirequest/explanation/parse-versus-resolve.md` — **required.** This phase
      is the "resolve" half of that doc, and you wrote the definition of the line.
- [ ] `docs/schemacache/explanation/relationship-inference.md` — **required.**
      Cardinality decided there is consumed here.
- [ ] `docs/apirequest/reference/query-grammar.md` — the input shape.
- [ ] `docs/pipeline/explanation/seven-stages.md` — this module is stage 3.

---

## If several boxes are unchecked

Unlike earlier phases, the gap here is most often *your own earlier work* rather than
external reading. If `relationship-inference.md` does not restore your understanding
of cardinality, or if phase 2's relationship tests were thin, fix that first —
debugging a planner against an unreliable schema cache is the most expensive way to
spend this phase.
