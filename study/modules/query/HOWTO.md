# HOWTO — study SQL generation

Phase 5. The hardest phase and the one everything else was building toward.
Deliverable: **you predict the emitted SQL, including the `LATERAL` joins**, and
the trace matches.

---

## 1. Predict the SQL — before reading

Four requests, in increasing difficulty. Write the SQL you expect, by hand,
before opening any source:

```
GET /projects?id=eq.1&select=id,name
GET /projects?select=id,clients(name)
GET /projects?select=id,clients(name)&clients.name=like.*Corp*
POST /projects  with Prefer: return=representation
```

**Commit these.** You will be wrong about the third and fourth in instructive
ways. Predicting the fourth correctly without having read the source would be
remarkable.

**Verify:** `probe trace` each one.

---

## 2. Start at `Statements.hs`, not `SqlFragment.hs`

121 lines, three functions: `mainRead`, `mainWrite`, `mainCall`. This is the
top of the module and the only place where the shape of a final statement is
visible in one screen.

**Verify:** you can describe the skeleton of each of the three statements before
knowing how any fragment is built.

**Gotcha:** starting in `SqlFragment.hs` is the most common way to lose this
phase. 712 lines of vocabulary with no narrative — you need the callers first.

---

## 3. Follow `readPlanToQuery` and find the recursion

[`QueryBuilder.hs`](../../../src/PostgREST/Query/QueryBuilder.hs). Follow one
node, then find where it recurses into embedded nodes.

**Verify:** you can state exactly what one embedded node contributes to the SQL —
the lateral subquery, the aggregation, the join condition.

**Gotcha:** the join condition comes from the `Relationship` resolved in Phase 4.
If you cannot say where it comes from, go back to `the-embedding-tree.md`; the
gap is there, not here.

---

## 4. Trace embedding at increasing depth

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace 'GET /projects?select=id,clients(name)'
```

Then two levels. Then three. Diff the SQL between depths — the *delta* shows the
recursion far more clearly than any single output.

**Verify:** you can point at the exact fragment each nesting level adds.

**Gotcha:** generated aliases make deep SQL hard to read. Consider a normalizer
that renames them consistently — but keep the raw output too, since alias
*generation* is itself a thing to understand.

---

## 5. Study the escaping boundary

The security core. Do this deliberately:

1. Find `escapeIdent` and `pgFmtIdent`
   ([`:166`](../../../src/PostgREST/Query/SqlFragment.hs)). Read the escaping
   rule exactly.
2. Find **every** call site of `pgFmtLit` ([`:170`](../../../src/PostgREST/Query/SqlFragment.hs))
   and justify each one. This is the real exercise.
3. Probe with hostile identifiers: quotes, backslashes, nulls, unicode
   normalization tricks, very long names.
4. Confirm in the trace that filter *values* appear as `$1`, `$2` — never inline.

**Verify:** you can state, unaided, which SQL positions are parameterized and
which are escaped, and demonstrate both in one trace.

**Gotcha:** you are studying, not pentesting. If you believe you have found a
real vulnerability, stop and use the project's security disclosure process — do
not open a public issue and do not publish a proof of concept.

---

## 6. Study `pgrst_source` and mutation SQL

Mutations write into a CTE named `pgrst_source`
([`:105`](../../../src/PostgREST/Query/SqlFragment.hs)) which the read plan then
projects from.

**Verify:** you can explain how `Prefer: return=representation` and
`return=minimal` produce different SQL, and why the CTE makes that cheap.

**Gotcha:** always probe mutations with `Prefer: tx=rollback` or your corpus
becomes order-dependent.

---

## 7. Read `PreQuery.hs` and the remaining fragments

68 lines. The `pre-request` hook — a genuine extension point.

---

## 8. Document

- `how-embedding-becomes-sql.md` — **diagram mandatory**. The single most
  valuable document in this study.
- `identifiers-vs-values.md` — the escaping/parameter boundary, with a traced
  example of each.
- `operators-to-sql.md` — scope ledger: every operator and the SQL it emits.

---

## Done when

- You predict the full SQL for a two-level embedded read with a filter on the
  embedded resource, and the trace matches modulo whitespace.
- You explain which positions are parameterized and which escaped, and why they
  are not interchangeable.
- You justify every `pgFmtLit` call site.
- You explain `pgrst_source` and the two `return=` modes.
- You explain every cast in a traced statement by reference to Phase 4.

---

## Gotchas

- **Do not start in `SqlFragment.hs`.**
- **Whitespace differences are noise; structure is signal.** Normalize.
- **Prepared statements hide repeats** — keep them disabled in the probe config.
- **`EXPLAIN` output is volatile** — costs and timings must be normalized or
  every re-run reports a false divergence.
- **The count query is not a second query in a second round trip.** Work out how
  it is combined.
- **Do not skip `mainCall`.** RPC generation has its own shape, and functions
  returning `SETOF` behave differently from scalar ones.
