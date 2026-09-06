# TOREAD — plan

Phase 4's reading slice. Light on external reading, heavy on your own earlier
documents — this is the phase where the compounding loop starts paying.

---

## Before predicting (stage 1)

**Your own earlier docs — all four, re-read:**
- [`../../docs/schemacache/reference/relationship-kinds.md`](../../docs/schemacache/reference/relationship-kinds.md)
- [`../../docs/schemacache/explanation/relationships-through-views.md`](../../docs/schemacache/explanation/relationships-through-views.md)
- [`../../docs/apirequest/reference/query-grammar.md`](../../docs/apirequest/reference/query-grammar.md)
- [`../../docs/apirequest/explanation/parse-versus-resolve.md`](../../docs/apirequest/explanation/parse-versus-resolve.md)

Together these *are* the planner's inputs. If any is thin, the gap shows up here
as an inability to predict, which is at least an honest signal.

---

## Before the taxonomy (stage 2)

**Source:**
- [`Plan.hs:94–166`](../../../src/PostgREST/Plan.hs) — the type declarations
  only: `CrudPlan`, `ActionPlan`, `DbActionPlan`, `InfoPlan`.
- [`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs) — all 123 lines.
- [`ReadPlan.hs`](../../../src/PostgREST/Plan/ReadPlan.hs) and
  [`MutatePlan.hs`](../../../src/PostgREST/Plan/MutatePlan.hs) — 93 lines
  together, both plain record types.

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the manual on type conversion and explicit casts. The
  coercion machinery only makes sense if you know what a cast can and cannot do.

---

## Before following request kinds (stage 3)

**Source:**
- [`Plan.hs`](../../../src/PostgREST/Plan.hs) — one request kind at a time,
  starting at `actionPlan` ([`:167`](../../../src/PostgREST/Plan.hs)).
- [`CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs) when you reach RPC.
- [`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs) when you reach
  media-type selection.

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual on function argument modes and `SETOF` /
  `RETURNS TABLE` — `CallPlan.hs` shapes arguments against these.

---

## Before disambiguation (stage 5)

**External:**
- postgrest.org — "Resource Embedding", the disambiguation and hint sections.
  Read them *after* forming your own model, then note every gap between the docs
  and the source. Those gaps are contribution candidates.

**From this repository:**
- [`test/spec/Feature/Query/`](../../../test/spec/Feature/Query/) — the embedding
  specs. The ambiguity assertions state the intended behaviour precisely.
- [`CHANGELOG.md`](../../../CHANGELOG.md) — `grep` for "ambiguous",
  "disambiguat", "hint". This behaviour has a long history and the entries name
  the cases that forced each rule.

---

## Before probing the restrictions (stage 6)

**Source:**
- Every `Left $ ApiRequestErr …` and `Left $ SchemaCacheErr …` in `Plan.hs` —
  `grep` for them. Each is a rejection you should be able to reproduce.
- [`Error/Types.hs:39–92`](../../../src/PostgREST/Error/Types.hs) — the
  `ApiRequestError` and `SchemaCacheError` constructors, for vocabulary. You will
  study rendering in Phase 7; here you only need the names.

---

## Deliberately not yet

- `QueryBuilder.hs` / `SqlFragment.hs` — Phase 5. The strong temptation here is
  to jump from "here is a plan tree" straight to "here is the SQL". Resist it:
  the tree-to-SQL walk is far easier to follow once you can draw the tree
  reliably, and much harder if you are learning both at once.
- `Error.hs` rendering — Phase 7. Constructor names are enough for now.

---

## Docs you will write

In [`../../docs/plan/`](../../docs/plan/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `the-embedding-tree.md` | explanation | **Diagram mandatory.** The structure Phase 5 walks — the single most load-bearing doc for the next phase |
| `coercion.md` | explanation | `CoercibleField`, and why Phase 5's SQL is full of casts |
| `disambiguation.md` | explanation | Why ambiguity is an error; the rules; the hint forms. Likely contribution candidate |
| `planner-errors.md` | reference | Scope ledger: every PGRST code, with a reproducing request |
| `plan-types.md` | reference | Scope ledger: the taxonomy and every `Coercible*` type |
| `read-a-plan-tree-from-sql.md` | how-to | Reconstructing the tree from a trace |

**`the-embedding-tree.md` and `coercion.md` are required reading for Phase 5.**
Phase 5 is the hardest phase in the study, and these two documents are what make
it tractable — write them for the version of you who starts it.
