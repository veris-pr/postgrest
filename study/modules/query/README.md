# query — plan becomes SQL

**Covers:** [`SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs) (712) ·
[`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) (284) ·
[`Statements.hs`](../../../src/PostgREST/Query/Statements.hs) (121) ·
[`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs) (68) ·
[`Query.hs`](../../../src/PostgREST/Query.hs) (58) — 1,243 LOC
**Phase:** 5

The payoff phase. Everything before this was building the inputs; this is where
a plan tree becomes a single SQL statement — including the recursive JSON
aggregation that turns arbitrarily nested resource embedding into **one round
trip to the database**.

That last point is PostgREST's central performance claim, and this module is
where it is cashed.

---

## The four entry points

[`QueryBuilder.hs:13`](../../../src/PostgREST/Query/QueryBuilder.hs) exports
exactly five things, and the first four are the whole surface:

| Function | Turns |
|---|---|
| `readPlanToQuery` | a `ReadPlanTree` into a `SELECT` — **the recursive one** |
| `readPlanToCountQuery` | the same tree into a count query reusing the where-clause |
| `mutatePlanToQuery` | a `MutatePlan` into `INSERT`/`UPDATE`/`DELETE` |
| `callPlanToQuery` | a `CallPlan` into a function call |
| `limitedQuery` | wraps with a limit |

[`Statements.hs`](../../../src/PostgREST/Query/Statements.hs) assembles these
into the three final statements: `mainWrite`, `mainRead`, `mainCall` — plus
`postExplain` for `Accept: application/vnd.pgrst.plan` and `mtSnippet` for
media-type-specific wrapping.

[`Query.hs`](../../../src/PostgREST/Query.hs) is 58 lines: `mainQuery` picks
which of the three to build.

---

## The safety design

This is the module where a mistake would be a CVE, and its design is worth
understanding for reasons far beyond PostgREST.

**Two positions, two mechanisms, never interchangeable:**

| Position | Mechanism | Where |
|---|---|---|
| **values** (filter operands, insert data) | bound **parameters** — the value never enters the SQL text | `Snippet` carries params separately |
| **identifiers** (table, column, schema names) | `escapeIdent` — quoted and internally escaped | [`pgFmtIdent`, `SqlFragment.hs:166`](../../../src/PostgREST/Query/SqlFragment.hs) |

Identifiers *cannot* be parameterized — no database protocol allows a bind
parameter in a table-name position — so they must be escaped. Values *can* be
parameterized, so they must never be escaped-and-interpolated instead. The entire
security posture of PostgREST rests on never confusing the two, and `Snippet`
(from `hasql`) is the type that keeps them apart mechanically.

**`pgFmtLit` exists too** ([`:170`](../../../src/PostgREST/Query/SqlFragment.hs))
— find every call site and satisfy yourself about each. That is a genuinely
useful exercise in reading security-critical code: not "is this function scary"
but "is every use of it justified".

---

## Key concepts

**`pgrst_source` is the seam.** `sourceCTEName = "pgrst_source"`
([`:105`](../../../src/PostgREST/Query/SqlFragment.hs)) — mutations write into a
CTE that the read plan then projects from. This is how
`Prefer: return=representation` works, and once you see it, mutation SQL stops
looking strange.

**Embedding compiles to `LATERAL` + `json_agg`.** Each embedded resource becomes
a lateral subquery aggregated into JSON, nested to match the plan tree. Cardinality
picks `json_agg` (array) versus a single object.

**Coercion appears as casts.** `pgFmtTableCoerce` and `pgFmtCoerceNamed`
([`:267`, `:272`](../../../src/PostgREST/Query/SqlFragment.hs)) apply the
transforms `CoercibleField` decided in Phase 4 — including user-defined data
representations, which appear as function calls in the SQL.

**Counting reuses the where-clause.** `readPlanToCountQuery` deliberately shares
the filter logic, so `count=exact` cannot disagree with the rows returned.

**Full-text search leaks through.** `cfToTsVector`
([`:256`](../../../src/PostgREST/Query/SqlFragment.hs)) — the FTS configuration
from the URL reaches the generated `to_tsvector` call.

---

## Traps

- **Reading `SqlFragment.hs` as a narrative.** It is a vocabulary of 712 lines.
  Look up fragments as `QueryBuilder.hs` calls them; do not read it front to
  back.
- **Missing the recursion.** `readPlanToQuery` calls itself for each embedded
  node. If you do not see the recursion you have not found the core of the
  module.
- **Assuming the SQL is pretty.** It is generated: heavy nesting, generated
  aliases, redundant-looking casts. Normalize whitespace in your probes and read
  the structure.
- **Assuming casts are noise.** Every one was decided in Phase 4 for a reason.
  A cast you cannot explain is a gap in your Phase 4 understanding.
- **Reading `PreQuery.hs` late.** 68 lines, and it explains the `pre-request`
  config hook — a real extension point that surprises people.
- **Concluding "parameterized therefore safe" without checking.** The interesting
  question is whether *every* value position is parameterized. Verify rather than
  assume; that verification is the most transferable skill in this phase.

---

## Docs

[`../../docs/query/`](../../docs/query/)
