# PREREQUISITES — query (phase 5)

**The strictest gate in the project.** Phase 5 is the wall, and the difference between
arriving prepared and arriving hopeful is measured in weeks rather than days. Do not
open this phase with boxes unchecked.

---

## Working prerequisites

- [ ] **Phase 4 green.** 3-level trees match the binary; ambiguous embeds return the
      same 300 *and* hint text; all three plan explanation docs written.
- [ ] `probe run --all` green for phases 0–4.
- [ ] **`probe trace` works well.** You will use it dozens of times a day this phase.
      If it is awkward, fix it now — that is a phase-0 debt and paying it here is
      cheaper than working around it.
- [ ] The split plan is written down.

## SQL — the real gate

Every box here is something you will write this phase. If you cannot write it now, you
will be learning SQL and porting simultaneously, which is the slowest available order.

- [ ] **You can write, unaided, a query returning authors each with a JSON array of
      their books, using `LATERAL` and `json_agg`.** Not adapted from an example —
      from scratch.
      → [level 4](../../READING.md#level-4--relational-thinking-and-sql-generation)
- [ ] You can explain what `LATERAL` permits that a plain subquery does not, and why
      that is exactly what nested embedding needs. → level 4
- [ ] You can explain why `json_agg` over an empty set yields `null` and what to wrap
      it in. → level 4
- [ ] You can write `json_build_object` and `row_to_json`, and say when each fits.
      → level 4
- [ ] You can write an `INSERT ... ON CONFLICT ... DO UPDATE ... RETURNING`. → level 4
- [ ] You can explain the difference between `LEFT JOIN LATERAL ... ON TRUE` and an
      inner lateral join, and what each does to row counts. → level 4
- [ ] You can read `EXPLAIN` output well enough to see whether two queries do the same
      work. → level 4

## Injection and escaping — non-negotiable

- [ ] You can explain the difference between escaping an **identifier** and
      parameterising a **literal**, and why conflating them is the classic injection
      path. → [level 4](../../READING.md#level-4--relational-thinking-and-sql-generation)
      + PostgreSQL manual on lexical structure
- [ ] You can name at least two positions in SQL where a value **cannot** be a bind
      parameter.
- [ ] You can explain how a quoted identifier containing a double quote must be
      escaped, and what happens if it is not.
- [ ] You can write a Hypothesis strategy generating hostile identifier strings.
      → [level 9](../../READING.md#level-9--testing-culture)

## Recursion and code generation

- [ ] You can write a recursive function producing a string from a tree, threading
      accumulated state (aliases, depth) through it.
- [ ] You can explain why generating deterministic names matters when the output is
      compared textually.

## Reading Haskell

- [ ] You can read a 700-line module of small composed functions and follow a value
      through several of them. → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read `neat-interpolation` quasi-quotes and know exactly what whitespace
      the result contains. → level 1
- [ ] You can read upstream's `Snippet` composition — `<>` over SQL fragments — and
      say where parameters go. → level 1 + `hasql` docs

## Concepts specific to this module

- [ ] You can explain why the whole response is assembled in the database rather than
      in the server, and what that buys.
- [ ] You can explain why **SQL-text parity** rather than row parity is the right gate
      here — and why lowering it would delete the phase's value.
- [ ] You can state what an empty embedded array must be, and what breaks if it is
      `null`.

## Scaffold docs you must have read

- [ ] `docs/plan/explanation/the-embedding-tree.md` — **required.** This phase walks
      that tree. If the diagram does not immediately restore the structure, fix the
      doc first.
- [ ] `docs/plan/explanation/coercion-resolution.md` — **required.** You are about to
      rely on every field having a resolved type.
- [ ] `docs/apirequest/reference/operators.md` — each operator becomes SQL here.
- [ ] `docs/probe/reference/verdicts.md` — re-read; this phase generates more
      `DIVERGENT` than all previous phases together.

---

## If any box is unchecked

**Stop and close it.** This is the one gate in the project worth being rigid about.
Phase 5 is hard *on its own terms*, and every unclosed box here becomes a second
problem tangled with the first: debugging generated SQL while also learning `LATERAL`
means never being sure which of the two is wrong. The `LATERAL` + `json_agg` box in
particular is a hard prerequisite, not an aspiration.
