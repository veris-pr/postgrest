# plan — request meets schema

**Covers:** [`Plan.hs`](../../../src/PostgREST/Plan.hs) (1,162) ·
[`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs) (123) ·
[`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs) (82) ·
[`CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs) (64) ·
[`ReadPlan.hs`](../../../src/PostgREST/Plan/ReadPlan.hs) (53) ·
[`MutatePlan.hs`](../../../src/PostgREST/Plan/MutatePlan.hs) (40) — 1,524 LOC
**Phase:** 4

The second-largest module and the one with the most interesting failure modes.
Here a parsed request meets a known schema and becomes something executable — or
is rejected with an error that says *why*.

This is rejection point 2. `actionPlan` is **pure**:

```haskell
actionPlan :: Action -> AppConfig -> ApiRequest -> SchemaCache -> Either Error ActionPlan
```
— [`Plan.hs:167`](../../../src/PostgREST/Plan.hs)

No `IO`. Everything it needs is an argument. That single signature is why the
planner is testable, why the schema cache exists as a value, and why planning
errors never touch the database.

---

## The plan taxonomy

[`Plan.hs:131`](../../../src/PostgREST/Plan.hs) — read this before anything else:

```
  ActionPlan
    ├── Db DbActionPlan
    │     ├── DbCrud IsDbExplain CrudPlan
    │     │     ├── WrappedReadPlan     -- GET / HEAD
    │     │     ├── MutateReadPlan      -- POST / PATCH / PUT / DELETE
    │     │     └── CallReadPlan        -- /rpc/…
    │     └── MayUseDb InspectPlan      -- OPTIONS
    └── NoDb InfoPlan
          ├── RelInfoPlan               -- info about a relation
          ├── RoutineInfoPlan           -- info about a function
          └── SchemaInfoPlan            -- info about the schema cache
```

Note `MutateReadPlan` and `CallReadPlan`: a mutation carries a *read* plan too,
because `Prefer: return=representation` means the write must also project a
result. Mutation and projection are not separate concerns here, and that fusion
shapes the SQL in Phase 5.

---

## Coercion — the idea worth the phase

[`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs) defines a parallel
vocabulary to `ApiRequest/Types.hs`, with everything prefixed `Coercible`:

| ApiRequest (parsed) | Plan (resolved) |
|---|---|
| `Field` | `CoercibleField` (`:41`) |
| `LogicTree` | `CoercibleLogicTree` (`:57`) |
| `Filter` | `CoercibleFilter` (`:62`) |
| `OrderTerm` | `CoercibleOrderTerm` (`:69`) |
| `SelectItem` | `CoercibleSelectField` (`:83`) |

The prefix is the whole point. Before planning, `id` is *text from a URL*. After
planning, it is a known column with a known type and a known conversion from the
text the client sent. **`CoercibleField` is where the type system of the database
meets the string soup of HTTP**, and it is the concept that makes Phase 5's
generated SQL make sense.

Also here: `RelJsonEmbedMode = JsonObject | JsonArray`
([`:92`](../../../src/PostgREST/Plan/Types.hs)) — whether an embedded resource
renders as an object or an array, decided by cardinality; and `SpreadType` /
`SpreadSelectField` for the `...` spread syntax.

---

## What each file is for

| File | Role |
|---|---|
| `Plan.hs` | `actionPlan` and all resolution: embedding, disambiguation, coercion, validation |
| `Plan/Types.hs` | the resolved vocabulary. Read second, right after the taxonomy |
| `Negotiate.hs` | media-type negotiation against the schema cache's media handlers |
| `CallPlan.hs` | RPC argument shaping |
| `ReadPlan.hs` / `MutatePlan.hs` | the plan record types |

---

## Key concepts

**The read plan is a tree.** Embedded resources nest, so the plan does too. Phase
5 walks this tree to emit nested `LATERAL` joins. If you cannot draw the tree, you
cannot predict the SQL.

**Ambiguity is an error, not a choice.** Two foreign keys between the same pair
of tables make `clients(name)` ambiguous, and PostgREST refuses rather than
guessing. The hint syntax (`clients!fk_name(name)`) is the client's way to
resolve it. This is a direct consequence of inferring relationships rather than
declaring them — Phase 2's design bet, paid for here.

**Errors carry remediation.** `SchemaCacheError`
([`Error/Types.hs:82`](../../../src/PostgREST/Error/Types.hs)) messages include
the candidate relationships and the fuzzy-matched table names. That is why the
cache has a fuzzy index.

**`IsDbExplain` rides along.** `DbCrud IsDbExplain CrudPlan` — asking for the
query plan (`Accept: application/vnd.pgrst.plan`) is a flag on the plan itself,
not a separate path.

---

## Traps

- **Reading `Plan.hs` linearly.** 1,162 lines. Follow one request kind at a time:
  a plain `GET`, then a `GET` with one embed, then a mutation, then an RPC call.
- **Skipping the coercion machinery** because it looks like plumbing. It is the
  phase's central idea and the reason Phase 5's SQL has casts in it.
- **Confusing the `Action` taxonomy with the `ActionPlan` taxonomy.** They
  mirror each other and are not the same. `Action` is what was asked;
  `ActionPlan` is what will happen.
- **Assuming embedding resolution is one pass.** It is not — spreads,
  `!inner`, aggregates, and star-expansion each transform the tree
  (see `expandStarSelectField`, [`Plan.hs:502`](../../../src/PostgREST/Plan.hs)).
- **Thinking a mutation has no read plan.** It does. `return=representation`
  requires it.
- **Assuming aggregates work everywhere.** They are explicitly rejected for
  to-many and M2M spreads ([`Plan.hs:807`](../../../src/PostgREST/Plan.hs)) —
  a real, findable restriction, and a good probe.

---

## Docs

[`../../docs/plan/`](../../docs/plan/)
