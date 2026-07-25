# plan

**Ports:** [`Plan.hs`](../../../src/PostgREST/Plan.hs) (**1,162**) ·
[`Types.hs`](../../../src/PostgREST/Plan/Types.hs) (123) ·
[`ReadPlan.hs`](../../../src/PostgREST/Plan/ReadPlan.hs) ·
[`MutatePlan.hs`](../../../src/PostgREST/Plan/MutatePlan.hs) ·
[`CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs) ·
[`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs)
**Phase:** 4 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/plan/README.md`](../../docs/plan/README.md)

---

## What this module is

Stage 3: `ApiRequest` (grammar, no knowledge) plus `SchemaCache` (knowledge, no
request) become an `ActionPlan` — a typed AST in which every name has been resolved,
every type is known, and nothing is left to decide.

This is where **resource embedding**, the feature PostgREST is known for, actually
happens.

```
   ApiRequest        SchemaCache
   (unresolved)      (what exists)
        └──────┬──────────┘
               ▼
         actionPlan
               │
    ┌──────────┴───────────┐
    ▼                      ▼
   Db DbActionPlan       NoDb InfoPlan
    ├─ DbCrud  CrudPlan   ├─ RelInfoPlan
    └─ MayUseDb           ├─ RoutineInfoPlan
        InspectPlan       └─ SchemaInfoPlan
```

`ActionPlan = Db DbActionPlan | NoDb InfoPlan`. The `NoDb` branch is why `OPTIONS`
and the root endpoint can answer without touching the database at all.

## The embedding tree

`GET /projects?select=name,tasks(title,assignee(name))` is a **tree**:

```
   projects                     ← root, from the path
   ├── name                     (column)
   └── tasks                    ← embed, via FK tasks.project_id
       ├── title                (column)
       └── assignee             ← embed, via FK tasks.assignee_id
           └── name             (column)
```

Building this tree separately from generating SQL is what makes arbitrary nesting
tractable. Phase 5 walks the tree; this phase decides its shape. Conflating the two
is the mistake that makes embedding feel impossible.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`types.py`](../../pyrest/plan/types.py) | `Types.hs` | `CoercibleField` and friends — the *resolved* vocabulary. Build first |
| [`read_plan.py`](../../pyrest/plan/read_plan.py) | `ReadPlan.hs` | The embedding tree |
| [`mutate_plan.py`](../../pyrest/plan/mutate_plan.py) | `MutatePlan.hs` | Insert/update/delete/upsert |
| [`call_plan.py`](../../pyrest/plan/call_plan.py) | `CallPlan.hs` | RPC: argument mode, params, routine binding |
| [`negotiate.py`](../../pyrest/plan/negotiate.py) | `Negotiate.hs` | RFC 7231 §3.4 against available media handlers |
| [`__init__.py`](../../pyrest/plan/__init__.py) | `Plan.hs` | `action_plan`. The bulk; read it in two passes |

## Key concepts to carry over

**"Coercible" is the whole point of the type vocabulary.** Compare
[`ApiRequest/Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs)'s `Filter` with
[`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs)'s `CoercibleFilter`: the
second knows the field's Postgres type and how to coerce a literal into it. Planning
*is* the act of turning the first into the second. Two similar-looking type
families with a resolution step between them is the design, not duplication.

**Disambiguation is a first-class error, not a fallback.** Two FKs from `tasks` to
`users` means `select=users(...)` is ambiguous, and PostgREST returns **300 Multiple
Choices** with a hint listing the candidates rather than picking one. That hint text
is part of parity. This is why phase 2 had to keep both relationships
distinguishable.

**Hints resolve ambiguity explicitly.** `select=assignee:users!fk_assignee(name)` —
alias, target, and hint. Read how the hint is matched: against constraint name,
column name, or relation.

**Negotiation lives here, not in `apirequest`.** It needs the schema cache's media
handlers to know what representations are available, so it cannot happen at parse
time. That placement is a consequence of schema-blindness in phase 3.

**`MayUseDb` is a real third state.** Some inspection plans may or may not need the
database depending on what is cached. Do not collapse it into `Db` or `NoDb`.

**Legacy target names produce warnings, not errors.** `legacyWarnings` returns
`[(Text, Text)]` and [`App.hs:213`](../../../src/PostgREST/App.hs) turns them into a
`Warning` header when `configUrlUseLegacyTargetNames` is on. Recent behaviour —
check the source rather than trusting this file.

## Parity traps

- **Embedding direction changes the SQL shape.** M2O embeds as a scalar object; O2M
  as an array. Getting cardinality wrong here produces valid SQL with the wrong
  response shape, which is worse than an error.
- **Self-referential embeds** (`employees(manager:employees(...))`) must terminate.
- **Spread embeds (`...`)** flatten the child into the parent. Different SQL, same
  tree shape.
- **Aggregates change what a node returns** and interact with `select` and `order` in
  ways worth a corpus case each.
- **Ordering by an embedded column** is only valid in some cardinalities. Read which.
- **`select=*` expands here**, using the schema. Column order comes from the catalog
  — phase 2's `attnum` ordering, and this is where losing it surfaces.
- **Filters on embedded resources** versus filters on the parent that *reference* an
  embed are different things (`tasks.title=eq.x` versus `!inner`). Read the
  distinction before building.
- **Computed relations** are functions acting as relationships; if phase 2 deferred
  them, they land here.
- **RPC argument mode** — single JSON object versus named parameters — depends on the
  routine's signature, and getting it wrong produces a confusing phase-6 error.

## Deliberately deferred

| Thing | To |
|---|---|
| Turning the tree into SQL | phase 5 |
| Executing anything | phase 6 |
| The 300/406 *responses* (this phase produces the error values) | phase 7 |
| `Warning` header emission | already in phase 1's pipeline; this phase supplies the data |
