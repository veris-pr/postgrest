# HOWTO — plan

Phase 4. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Barely delegable. `types.py` is mechanical; everything else is judgement about
resolution and ambiguity, which is what this phase teaches.

---

## 0. Predict

Before reading `Plan.hs`:

1. Draw the tree for `GET /projects?select=name,tasks(title,assignee(name))`.
2. `tasks` has two FKs to `users`. What should `select=users(name)` do — pick one,
   error, or return both? Which status?
3. Where does content negotiation happen, and why can it not happen in phase 3?
4. What has to be known about a field before SQL can be generated for a filter on it?

Question 4 is the phase in one sentence. Answer it before you read the answer.

## 1. Read `Plan/Types.hs` beside `ApiRequest/Types.hs`

123 lines against 279. Put them side by side and diff them mentally: `Filter` versus
`CoercibleFilter`, `Field` versus `CoercibleField`. What has been *added* is exactly
what planning does.

*Verify:* you can state, for one field, what is known after planning that was not
known before.

## 2. `types.py`

Port the resolved vocabulary. Mechanical, delegable.

*Gotcha:* keep the two vocabularies genuinely separate — `apirequest.types.Filter`
and `plan.types.CoercibleFilter` are different types. Reusing one for both destroys
the distinction the phase exists to teach, and mypy will stop catching unresolved
fields reaching phase 5.

## 3. `negotiate.py` — small and self-contained

RFC 7231 §3.4 against the cache's media handlers. Do this early: it is independent,
it is small, and it gives you a working piece before the hard part.

*Verify:* every 406 condition matches the binary. `Accept: */*`, a quality-ranked
list, an unsupported type, a routine with a custom media handler.

## 4. `read_plan.py` — the embedding tree

Build the tree first with **no** filters, order, or aggregates: just nested columns.
Get the shape right, then add features to nodes.

Order within: root node → one-level embed → cardinality decision → nesting →
aliases → hints → disambiguation error → spread → filters on nodes → order →
aggregates → `select=*` expansion.

*Verify after each*, with a corpus case. Not at the end.

*Gotcha — cardinality.* M2O becomes a scalar object, O2M an array. Wrong cardinality
gives valid SQL and the wrong response shape, which no SQL-level check catches. Test
both directions of every relationship in your fixture.

*Gotcha — disambiguation.* The 300 and its hint text are parity surface. Get the
message right, not merely the status.

## 5. `mutate_plan.py`

Insert, update, delete, upsert. Columns come from the payload; `on_conflict` and
`Prefer: resolution=` interact.

*Verify:* the columns a write touches match the binary's for a payload with extra and
missing keys.

## 6. `call_plan.py`

RPC. Argument mode depends on the routine signature from phase 2, and this is where a
wrong volatility or param list from phase 2 finally shows up.

*Verify:* a `STABLE` function via GET, a `VOLATILE` one via POST, one with a single
JSON param, one with named params, one returning `SETOF`.

## 7. `__init__.py` — `action_plan`

Two passes over the source: the read path first, everything else second. 1,162 lines
does not read linearly.

Dispatch to `Db (DbCrud | MayUseDb)` or `NoDb (RelInfo | RoutineInfo | SchemaInfo)`.
Keep `MayUseDb` distinct.

*Verify:* `probe run corpus/phase-4/` — trees, disambiguation, negotiation,
coercion, spread, computed relations.

## 8. Documentation

- `explanation/the-embedding-tree.md` — **diagram mandatory**
- `explanation/disambiguation.md` — including the exact hint format
- `explanation/coercion-resolution.md` — what breaks without resolved types
- `reference/plan-types.md` — ledger of every `ActionPlan` variant
- `reference/negotiation.md`
- `how-to/draw-an-embedding-tree.md`
- `tutorials/plan-a-three-level-request.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 4:

- 3-level nested request matches the binary
- ambiguous embed returns the same 300 **and the same hint text**
- negotiation returns the same 406 conditions
- **you can draw the tree for a novel nested request before running it, and be right**

## Gotchas worth a day each

**Do not generate SQL here.** The temptation is constant, because you can see what the
SQL should be. Resist: the separation is what makes phase 5 possible at all, and a
plan that has secretly become a SQL builder cannot be tested independently.

**Two type vocabularies is not duplication.** You will want to collapse
`Filter`/`CoercibleFilter`. Don't — that collapse is what stops the compiler telling
you an unresolved field reached phase 5.

**Cardinality errors are invisible to SQL checks.** Row-level equality passes; only
the response shape differs. Test the *shape* explicitly, both directions.

**Read `Plan.hs` twice, deliberately.** Reading 1,162 lines once, linearly, produces
the feeling of having read it and little else. Read path first; everything else
second.

**Phase 2 debts come due here.** If cardinality inference or routine metadata was
approximate, this is where it surfaces — as a plan bug that is really a cache bug.
When something is inexplicable, check the cache before debugging the planner.
