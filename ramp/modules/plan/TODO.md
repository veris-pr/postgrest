# TODO — plan

Phase 4. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the
same commit.

Delegable: `types.py` only. Resolution, cardinality, and disambiguation are not.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 3 green: operator ledger complete, parse errors match the binary's text,
      docs done

## Predict

- [ ] Draw the tree for `select=name,tasks(title,assignee(name))`, committed before
      reading `Plan.hs`
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–4
      — *accept:* question 4's answer is in your own words before you read upstream's
- [ ] Annotate what you got wrong after reading

## types.py — delegable

- [ ] `CoercibleField`, `CoercibleFilter`, `CoercibleLogicTree`, `CoercibleOrderTerm`
      — *accept:* mirrors [`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs);
        **separate types** from `apirequest.types`, not aliases
- [ ] `ActionPlan` union: `Db(DbCrud | MayUseDb)` | `NoDb(RelInfo | RoutineInfo |
      SchemaInfo)`
      — *accept:* `MayUseDb` is distinct, not collapsed; `match` exhaustive under mypy
- [ ] A test proves an unresolved `apirequest` field cannot be used where a
      `CoercibleField` is required
      — *accept:* mypy rejects it; this is the guarantee the split buys

## negotiate.py

- [ ] RFC 7231 §3.4 matching against the cache's media handlers + tests
- [ ] `Accept: */*`, quality-ranked lists, unsupported types
      — *accept:* one test each; 406 conditions match the binary
- [ ] Custom media handlers on routines
      — *accept:* per [`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs)
- [ ] Ledger rows in `reference/negotiation.md`

## read_plan.py — the core

- [ ] Root node from the path, columns only, no features
      — *accept:* the simplest possible tree, tested
- [ ] One-level embed via a plain FK
- [ ] **Cardinality decision:** M2O → scalar object, O2M → array
      — *accept:* a test asserts the *response shape* per direction, not just the rows
- [ ] Arbitrary nesting depth
      — *accept:* a 3-level corpus case matching the binary
- [ ] Self-referential embeds terminate
      — *accept:* `employees(manager:employees(name))` does not recurse forever
- [ ] Aliases (`alias:target`)
- [ ] Hints (`target!hint`) — matched against constraint name, column, or relation
      — *accept:* the matching rule is read from source and documented
- [ ] **Disambiguation error:** two FKs to one table → 300 with a candidate hint
      — *accept:* status **and hint text** match the binary exactly
- [ ] Spread embeds (`...`)
- [ ] Filters on embedded nodes, and `!inner` semantics
      — *accept:* the distinction between filtering a child and constraining the
        parent is tested separately
- [ ] `order=` on embedded columns, in the cardinalities where it is valid
      — *accept:* invalid cardinalities produce upstream's error
- [ ] Aggregates on nodes
- [ ] `select=*` expansion using the schema, in catalog `attnum` order
      — *accept:* column order matches the binary; this is where phase 2's ordering
        pays off
- [ ] Computed relations, if phase 2 deferred them
      — *accept:* ledger row either way

## mutate_plan.py

- [ ] Insert: columns from the payload
      — *accept:* extra and missing keys behave as upstream's do
- [ ] Update, delete
- [ ] Upsert with `on_conflict` and `Prefer: resolution=`
      — *accept:* both resolution values tested
- [ ] Bulk writes (array payload)

## call_plan.py

- [ ] Routine binding from the schema cache
- [ ] Argument mode: single JSON object versus named params, from the signature
      — *accept:* both, and the choice rule is documented
- [ ] `STABLE` via GET, `VOLATILE` via POST
      — *accept:* volatility from phase 2 is actually consumed here
- [ ] `SETOF` versus scalar versus row returns

## __init__.py

- [ ] `action_plan` dispatching to all five plan variants
- [ ] `legacy_warnings` returning the pairs
      [`App.hs:213`](../../../src/PostgREST/App.hs) consumes
      — *accept:* the `Warning` header appears only when the config flag is on

## Verify

- [ ] `probe run corpus/phase-4/` green
- [ ] `probe run --all` green for phases 0–3
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/the-embedding-tree.md` — **diagram mandatory**, `In PostgREST`
- [ ] `explanation/disambiguation.md` — the exact hint format
- [ ] `explanation/coercion-resolution.md` — what breaks without resolved types
- [ ] `reference/plan-types.md` — **ledger** of every variant
- [ ] `reference/negotiation.md`
- [ ] `how-to/draw-an-embedding-tree.md`
- [ ] `tutorials/plan-a-three-level-request.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
