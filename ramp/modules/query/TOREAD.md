# TOREAD — query (phase 5)

Read in this order. This phase's reading is heavier than any other and it is
front-loaded on purpose: `sql_fragment.py` must be right the first time.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. Write the SQL from what you know — the diff against reality is the point.

## Before `sql_fragment.py`

**Curriculum:** [level 4](../../READING.md#level-4--relational-thinking-and-sql-generation)

| Read | For |
|---|---|
| PostgreSQL manual — **Lexical Structure** | identifier quoting rules, exactly. Read this properly; escaping is derived from it |
| PostgreSQL manual — **String Constants** including `E''` and dollar quoting | what a literal can be |
| `hasql` docs on Hackage — `Snippet` | how upstream composes SQL with parameters, which is the model for `Fragment` |
| `asyncpg` docs — parameter binding, `$1` numbering | the port's parameter mechanism, and its differences from `hasql`'s |
| Hypothesis docs — text strategies | for the hostile-identifier property |

**Upstream source:** [`SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs)
— **read every function.** All 712 lines. This is the one file in the project where
skimming is a bad idea, because what you skip is what escapes user input.

While reading, build the list of **positions that cannot be parameterised.** It goes
in `reference/fragments.md` and it is the audit surface for the rest of the project.

## Before the builder

**Curriculum:**

- PostgreSQL manual — `SELECT`, the **`LATERAL`** section. Read twice. Then write the
  authors-with-books query from the gate again, from scratch, to prove it stuck.
- PostgreSQL manual — **JSON Functions and Operators**: `json_agg`,
  `json_build_object`, `row_to_json`, and what each does with an empty input.
- Fontaine, *The Art of PostgreSQL* — the query-writing chapters, if not already done.
- CMU 15-445 lectures on query execution and joins — much more useful now than at
  level 2.

**Upstream source, in order:**

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Query.hs`](../../../src/PostgREST/Query.hs) | small | `MainQuery`'s five fields and what each is for. Read the TODO comment about OpenAPI |
| 2 | [`Statements.hs`](../../../src/PostgREST/Query/Statements.hs) | 121 | final assembly — read before the builder, so you know what it must produce |
| 3 | [`PreQuery.hs`](../../../src/PostgREST/Query/PreQuery.hs) | small | `txVarQuery`, `preReqQuery`. Phase 6 depends on this |
| 4 | [`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) — read path | 284 | **the recursive `LATERAL` + `json_agg`.** Read three times |
| 5 | [`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) — write path | | mutations |

`QueryBuilder.hs` is only 284 lines and it is the densest file in the project. Its
brevity is not simplicity — it is composition over the fragments from
`SqlFragment.hs`, so it is unreadable until those are familiar. That is why
`sql_fragment.py` comes first.

## Alongside the builder: `probe trace`, constantly

Not reading exactly, but the habit that makes this phase work. For every question
about generated SQL, **look** rather than reason. Every question you answer by
inspection instead of inference is an hour saved, and there are many questions.

## Upstream tests, as specification

These define what your SQL must accomplish. Read for **behavioural intent**; log
anything ported into
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

| File | Covers |
|---|---|
| [`QuerySpec.hs`](../../../test/spec/Feature/Query/QuerySpec.hs) | the largest; read in slices as you build |
| [`InsertSpec.hs`](../../../test/spec/Feature/Query/InsertSpec.hs), [`UpdateSpec.hs`](../../../test/spec/Feature/Query/UpdateSpec.hs), [`DeleteSpec.hs`](../../../test/spec/Feature/Query/DeleteSpec.hs), [`UpsertSpec.hs`](../../../test/spec/Feature/Query/UpsertSpec.hs) | mutations, one per step 8 item |
| [`AggregateFunctionsSpec.hs`](../../../test/spec/Feature/Query/AggregateFunctionsSpec.hs) | aggregates |
| [`RangeSpec.hs`](../../../test/spec/Feature/Query/RangeSpec.hs) | `LIMIT`/`OFFSET` placement |
| [`SingularSpec.hs`](../../../test/spec/Feature/Query/SingularSpec.hs) | single-object responses |
| [`PlanSpec.hs`](../../../test/spec/Feature/Query/PlanSpec.hs) | `EXPLAIN` output |
| [`PreparedStatementsSpec.hs`](../../../test/spec/Feature/Query/PreparedStatementsSpec.hs) | prepared-statement differences |
| [`PgSafeUpdateSpec.hs`](../../../test/spec/Feature/Query/PgSafeUpdateSpec.hs) | `max-affected` |
| [`UnicodeSpec.hs`](../../../test/spec/Feature/Query/UnicodeSpec.hs) | non-ASCII identifiers reaching SQL |

## Before mutations

**Curriculum:** PostgreSQL manual on `INSERT ... ON CONFLICT` and `RETURNING`.

## Alongside — needed at phase 6

[level 5](../../READING.md#level-5--transactions-roles-and-row-level-security) —
PostgreSQL **Concurrency Control** (ch 13) and **Row Security Policies** (§5.9).
Phase 6 is the security model and it is shorter than this phase, so there is less room
to prepare inside it. Start whenever this phase gives you an evening.

---

## Prerequisite scaffold docs

Your own, required before building:

- [`docs/plan/explanation/the-embedding-tree.md`](../../docs/plan/README.md) —
  **required.** This phase walks that tree; the diagram is the map.
- [`docs/plan/explanation/coercion-resolution.md`](../../docs/plan/README.md) —
  **required.** You rely on every field having a resolved type.
- [`docs/apirequest/reference/operators.md`](../../docs/apirequest/README.md) — each
  operator becomes SQL here; the ledger is your checklist.
- [`docs/schemacache/reference/cache-contents.md`](../../docs/schemacache/README.md) —
  column order originates there and is compared textually here.
- [`docs/probe/reference/verdicts.md`](../../docs/probe/README.md) — re-read.

---

## Docs you will write

Phase 5 is open until all seven are off `planned` in
[`../../docs/query/README.md`](../../docs/query/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `embedding-as-lateral-json.md` | explanation | **Diagram mandatory.** Tree → one statement, per level. `In PostgREST` section. |
| `one-statement-per-request.md` | explanation | Why assembly happens in the database. |
| `escaping-is-the-security-boundary.md` | explanation | **The complete list of non-parameterisable positions** and how each is escaped. The most important doc in the project. |
| `fragments.md` | reference | **Scope ledger:** every fragment, what it emits, port status. |
| `generated-sql.md` | reference | Annotated canonical SQL per action, plus the whitespace normalization rule. |
| `diff-generated-sql.md` | how-to | Port versus upstream for one request. |
| `predict-the-sql.md` | tutorial | **Last.** Built from your §0/§2 prediction diff. Clean checkout. |

All three explanation docs are yours and never delegated
([`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary)).
`escaping-is-the-security-boundary.md` is the one to write most carefully: it is the
document a future reader — or a future you adding an operator — will rely on to avoid
introducing a vulnerability.
