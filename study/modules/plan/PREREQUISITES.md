# PREREQUISITES — plan

The gate before Phase 4.

## Concept self-test

- [ ] You can name the four relationship cardinalities and how each is detected.
      → your own
      [`../../docs/schemacache/reference/relationship-kinds.md`](../../docs/schemacache/reference/relationship-kinds.md)
- [ ] You can explain relationship inference through views, including a case that
      breaks it. → your own
      [`../../docs/schemacache/explanation/relationships-through-views.md`](../../docs/schemacache/explanation/relationships-through-views.md)
- [ ] You can write down the parsed `SelectItem` structure for a nested
      `select=` by hand. → your own
      [`../../docs/apirequest/reference/query-grammar.md`](../../docs/apirequest/reference/query-grammar.md)
- [ ] You can distinguish an alias from a hint in embed syntax. → *ibid.*
- [ ] You can read a recursive tree type and write an example value by hand.
      → [`../../READING.md`](../../READING.md) *Level 0*
- [ ] You can read `Either e a` returned from a pure function and explain what
      that says about where errors can occur. → *Level 0*
- [ ] You can explain PostgreSQL type coercion — what an explicit cast does, and
      why sending everything as text and casting is a coherent strategy.
      → *Level 1*
- [ ] You can explain why a to-one embed should render as an object and a to-many
      as an array. → *Level 1*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phase 1 green.** You know `actionPlan` is pure and takes the schema cache
      as an argument.
- [ ] **Phase 2 green.** Non-negotiable. The planner's entire job is resolving
      request text against the cache; without Phase 2 this phase is unreadable.
- [ ] **Phase 3 green.** You know what a parsed request looks like before
      resolution.

## Read first

- [ ] [`README.md`](README.md) — especially the plan taxonomy and the coercion
      table.
- [ ] Your own `relationship-kinds.md` and `query-grammar.md`. This phase is
      where the two meet, and it is the first place the compounding loop really
      pays: without those two documents you would be re-deriving Phases 2 and 3
      while trying to read 1,162 new lines.
