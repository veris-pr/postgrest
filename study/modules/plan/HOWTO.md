# HOWTO — study the planner

Phase 4. Deliverable: you can **draw the plan tree before running the request**,
and you are right.

---

## 1. Predict the resolution errors

Before reading. For each, predict the PGRST code, the message shape, and whether
any remediation hint appears:

```
GET /projects?select=nonexistent(name)
GET /projects?select=clients(name)        (two FKs to clients → ambiguous)
GET /projekts                              (typo — is there a hint?)
GET /projects?select=clients!wrong_fk(name)
GET /projects?select=id.sum()              (aggregate where not allowed)
GET /projects?select=...clients(name)      (spread on a to-many)
PATCH /projects                            (no filter)
GET /rpc/nonexistent
GET /projects?order=nonexistent.desc
GET /projects?select=id::nosuchtype
```

**Commit before reading.** The remediation-hint question is the interesting one —
predict *which* errors carry candidates and which do not.

---

## 2. Read the taxonomy, then `Plan/Types.hs`

`ActionPlan` ([`Plan.hs:131`](../../../src/PostgREST/Plan.hs)) down through
`CrudPlan` and `InfoPlan`. Then all 123 lines of
[`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs).

**Verify:** you can state, for each `Coercible*` type, what it knows that its
`ApiRequest` counterpart does not.

**Gotcha:** the answer is always some combination of *which column*, *what type*,
and *how to convert*. If you cannot say which for a given type, you have not read
it closely enough — and Phase 5 will be opaque.

---

## 3. Follow one request kind at a time

In this order, each all the way through `Plan.hs`:

1. plain `GET` — the simplest complete path
2. `GET` with one embed — the tree appears
3. `GET` with a nested embed and a filter on the embedded resource
4. mutation — note the read plan riding along
5. RPC — `CallPlan.hs` and argument shaping

**Verify:** after each, you can name the functions the path went through.

**Gotcha:** embedding resolution is multi-pass. Star expansion, spread handling,
`!inner` promotion, and aggregate validation each rewrite the tree. Find the
passes and their order — the order is load-bearing.

---

## 4. Draw plan trees before probing

Take a three-level embedded request. **Draw the tree first** — nodes,
cardinalities, join types, embed modes (`JsonObject` vs `JsonArray`) — then
check.

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace 'GET /projects?select=id,clients(name,contacts(email))'
```

The SQL structure reveals the tree even without a plan dump.

**Verify:** your drawn tree matches. Where it does not, the mismatch names the
resolution rule you are missing.

---

## 5. Study disambiguation properly

The richest part of the module and the source of the most upstream questions.

1. Find or create two foreign keys between the same pair of tables.
2. Embed without a hint. Predict the error and its candidate list.
3. Resolve with a hint. Predict which syntax forms are accepted — constraint
   name, column name, both?

**Verify:** you can state the disambiguation rules unaided, including which hint
forms work.

**Gotcha:** hints can name different things. Determine exactly what a hint is
matched against — that is a precise, citable fact, and it is worth being able to
state it.

---

## 6. Probe the restrictions

`Plan.hs` rejects several things explicitly — aggregates on to-many spreads
([`:807`](../../../src/PostgREST/Plan.hs)), aggregates where not allowed
([`:829`](../../../src/PostgREST/Plan.hs)). Find every explicit rejection and
probe it.

**Verify:** a scope ledger of planner errors, each with a reproducing request.

---

## 7. Document

- `the-embedding-tree.md` — **diagram mandatory**. Draw from memory, correct.
- `coercion.md` — what `CoercibleField` is for and what breaks without it.
- `planner-errors.md` — scope ledger of every PGRST code this module can emit,
  each with a reproducing request and a citation.

---

## Done when

- You draw the plan tree for a 3-level nested request before running it, and it
  matches.
- You explain why ambiguity is an error rather than a heuristic choice.
- You explain `CoercibleField` and what would break without it.
- You have a reproducing request for every planner error code.
- You can state the disambiguation rules and the accepted hint forms unaided.

---

## Gotchas

- **The plan tree and the response shape are not the same tree.** Spreads flatten;
  `!inner` changes join semantics without changing nesting.
- **`JsonObject` vs `JsonArray` is decided by cardinality**, not by syntax. This
  is why embedding a to-one gives an object and a to-many gives an array — and
  it is a frequent source of client confusion worth being precise about.
- **`OPTIONS` takes `MayUseDb`.** Work out why "may".
- **Mutations plan a read.** Missing this makes Phase 5's mutation SQL look
  bizarre.
- **Do not conflate planner rejections with parser rejections.** Keep the Phase 3
  boundary sharp; most "which error is this" questions live exactly there.
