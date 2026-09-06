# TODO — plan

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] Predict code, message shape, and remediation hints for the 10 requests in
      `HOWTO.md §1`. *Accept:* committed before reading. **Not delegable.**
- [ ] Predict which errors carry candidate lists or fuzzy-matched suggestions.
      *Accept:* a per-error yes/no, then verified.

## Read

- [ ] Read the `ActionPlan` taxonomy
      ([`Plan.hs:131`](../../../src/PostgREST/Plan.hs)) and draw it.
      *Accept:* a diagram covering `Db`/`NoDb`, `CrudPlan`, `InfoPlan`.
- [ ] Read [`Plan/Types.hs`](../../../src/PostgREST/Plan/Types.hs) completely.
      *Accept:* for each `Coercible*` type, what it knows that its `ApiRequest`
      counterpart does not.
- [ ] Follow a plain `GET` through `Plan.hs`. *Accept:* the function path named.
- [ ] Follow a `GET` with one embed. *Accept:* where the tree is constructed.
- [ ] Follow a nested embed with a filter on the embedded resource.
      *Accept:* how the filter attaches to the right node.
- [ ] Follow a mutation. *Accept:* you can point at the read plan it carries.
- [ ] Follow an RPC call through [`CallPlan.hs`](../../../src/PostgREST/Plan/CallPlan.hs).
      *Accept:* how arguments are shaped, and how `Inv` vs `InvRead` differ.
- [ ] Read [`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs).
      *Accept:* how media handlers from the schema cache are selected.
- [ ] Identify every tree-rewriting pass and its order — star expansion, spread,
      `!inner`, aggregate validation. *Accept:* an ordered list with citations.

## Probe

- [ ] Draw the plan tree for a 3-level embedded request, then trace it.
      *Accept:* drawing first; mismatches noted with the rule you were missing.
- [ ] Build the ambiguity case: two FKs between the same tables. Predict the
      error and its candidate list. *Accept:* case in `probe/corpus/phase-4/`.
- [ ] Determine exactly what a hint is matched against. *Accept:* cited to
      source and confirmed by probe across every hint form.
- [ ] Probe every explicit rejection in `Plan.hs`. *Accept:* a reproducing
      request per rejection.
- [ ] Compare `JsonObject` vs `JsonArray` embed modes across cardinalities.
      *Accept:* predicted then verified for M2O, O2M, O2O, M2M.

## Catalogue

- [ ] `[delegable]` `docs/plan/reference/planner-errors.md` — scope ledger: every
      PGRST code this module emits, its constructor, its citation.
      *Accept:* nothing omitted; exact message templates preserved.
- [ ] `[delegable]` `docs/plan/reference/plan-types.md` — scope ledger of the
      `ActionPlan` taxonomy and every `Coercible*` type.

## Document

- [ ] `docs/plan/explanation/the-embedding-tree.md` — **diagram mandatory**,
      from memory then corrected. **Not delegable.**
- [ ] `docs/plan/explanation/coercion.md` — what `CoercibleField` is for, what
      breaks without it, and how it shapes Phase 5's SQL. **Not delegable.**
- [ ] `docs/plan/explanation/disambiguation.md` — why ambiguity is an error, the
      rules, and the accepted hint forms. **Not delegable.**
- [ ] `docs/plan/how-to/read-a-plan-tree-from-sql.md` — reconstructing the tree
      from a trace, since there is no plan dump.

## Ledger

- [ ] What does `Plan.hs` do that your docs do not cover? *Accept:* each item
      becomes a later TODO or an out-of-scope line with a reason.

## Contribution opportunity

- [ ] Disambiguation and embedding errors generate recurring upstream questions.
      If your `disambiguation.md` is clearer than the current documentation, that
      is a docs PR. *Accept:* an issue or PR, or a written note on why not.

## Open questions

- [ ] Why is `OPTIONS` planned as `MayUseDb` rather than `NoDb`?
- [ ] Is there a depth limit on embedding, and where would it be enforced?
- [ ] How does a self-referential embed terminate?
- [ ] What decides `!inner` promotion, and does it change the emitted join or
      only the filter placement?
