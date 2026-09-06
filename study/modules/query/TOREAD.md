# TOREAD — query

Phase 5's reading slice. The heaviest external reading in the study, because the
SQL techniques must be familiar before the generated SQL is legible.

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/plan/explanation/the-embedding-tree.md`](../../docs/plan/explanation/the-embedding-tree.md)
- [`../../docs/plan/explanation/coercion.md`](../../docs/plan/explanation/coercion.md)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: `LATERAL`, `json_agg`, `json_build_object`, and CTEs.
  Write a nested-JSON query by hand before predicting PostgREST's. You cannot
  predict SQL you could not write.

---

## Before `Statements.hs` (stage 2)

**Source:**
- [`Query/Statements.hs`](../../../src/PostgREST/Query/Statements.hs) — 121 lines.
- [`Query.hs`](../../../src/PostgREST/Query.hs) — 58 lines.

**Background:**
- `hasql`'s `Snippet` documentation — enough to know that a `Snippet` carries SQL
  text *and* parameters as separate things. That separation is the security
  design; understanding the type makes the rest obvious.

---

## Before `QueryBuilder.hs` (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 0 — Haskell*: recursion over `Data.Tree`. `QueryBuilder.hs` imports
  `Data.Tree (Tree(..))` directly; if `Tree` recursion is not comfortable, fix
  that first.

**Source:**
- [`Query/QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs) — start
  at `readPlanToQuery`.
- [`Query/SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs) — **as a
  lookup table only.** Look up each fragment as `QueryBuilder.hs` calls it. Do
  not read it front to back.

---

## Before the security study (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 4 — SQL generation & injection safety*: the OWASP SQL Injection
  Prevention Cheat Sheet, and the PostgreSQL manual on `quote_ident`,
  `quote_literal`, and `format()`. Both, properly, before reading `escapeIdent`.
- *Level 4*: the PostgreSQL frontend/backend protocol on extended query and bind
  parameters — so you know what `$1` actually is on the wire rather than treating
  it as a string-substitution convention.

**Source:**
- [`SqlFragment.hs:105–200`](../../../src/PostgREST/Query/SqlFragment.hs) —
  `sourceCTE`, `pgFmtIdent`, `pgFmtLit`, `escapeIdentList`.
- Every call site of `pgFmtLit` — `grep`, then read each in context.

**From this repository:**
- [`SECURITY`-related sections of `CONTRIBUTING.md`](../../../CONTRIBUTING.md) —
  find the disclosure process *before* you go looking, so you are not deciding
  what to do under time pressure.

---

## Before mutation SQL (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual on data-modifying statements in `WITH` —
  `INSERT … RETURNING` inside a CTE. This is exactly the `pgrst_source`
  mechanism, and knowing the SQL feature makes the design obvious rather than
  clever.

**External:**
- postgrest.org — the "Prefer" and mutation pages, read after forming your model.

---

## Alongside, when something surprises you

- [`test/spec/Feature/Query/`](../../../test/spec/Feature/Query/) — the largest
  part of the upstream spec suite, and it exercises SQL generation exhaustively.
  When a trace surprises you, there is usually an assertion here naming the case.
- [`CHANGELOG.md`](../../../CHANGELOG.md) — `grep` for the fragment or operator.
- `git log -p -- src/PostgREST/Query/SqlFragment.hs`.

---

## Deliberately not yet

- `MainTx.hs` — how the statement is *executed*, with roles and GUCs, is Phase 6.
  Here the statement is the artifact; how it gets run is next.
- `Error.hs` — how a database error becomes an HTTP response is Phase 7.

---

## Docs you will write

In [`../../docs/query/`](../../docs/query/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `how-embedding-becomes-sql.md` | explanation | **Diagram mandatory.** The single most valuable document in this study |
| `identifiers-vs-values.md` | explanation | The security design, with traced examples. The most transferable thing you will write |
| `the-source-cte.md` | explanation | `pgrst_source`, mutations, `return=` modes |
| `operators-to-sql.md` | reference | Scope ledger: every operator → its SQL |
| `sql-fragments.md` | reference | Scope ledger: the `pgFmt*` vocabulary |
| `read-generated-sql.md` | how-to | Reading deep generated SQL without losing the thread |

**`identifiers-vs-values.md` outlives this project.** It is a clear worked example
of a design that makes a whole vulnerability class structurally impossible —
worth writing well enough to reuse elsewhere.
