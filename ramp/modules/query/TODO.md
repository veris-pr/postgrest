# TODO — query

Phase 5, the wall. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test
in the same commit.

**Not delegable.** Hardest module, and the security boundary.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked — including writing a
      `LATERAL` + `json_agg` query unaided
- [ ] Phase 4 green: 3-level trees match, disambiguation hint text matches, docs done
- [ ] `probe run --all` green for phases 0–4
- [ ] The split plan is written down ([`HOWTO.md`](HOWTO.md), "Before starting")

## Predict

- [ ] Hand-write the full SQL for `GET /projects?select=name,tasks(title)`, committed
      before reading `QueryBuilder.hs`
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–4
- [ ] After §2, commit the enumerated diff between your SQL and the real SQL
      — *accept:* differences listed individually, not summarised

## sql_fragment.py — before anything consumes it

- [ ] `Fragment` type carrying `(text, params)`, composable
      — *accept:* **no** string-formatting method on it; a test asserts that
        interpolating user data is not expressible through the public API
- [ ] `quote_identifier` — quoted, internal quotes doubled
- [ ] Literal handling — parameter wherever a parameter is possible
- [ ] **Escaping test suite, before any fragment uses these**
      — *accept:* one test class each for `"`, `\`, `\0`, unicode, 63+ byte names,
        SQL keywords as identifiers; all match the binary
- [ ] Hypothesis property over identifier strings
      — *accept:* has found at least one case you then pinned in the corpus
- [ ] **Enumerate every non-parameterisable position** in
      `reference/fragments.md`
      — *accept:* the list is complete and each entry says how it is escaped instead
- [ ] The fragments themselves, one commit per group
      — *accept:* every fragment in `SqlFragment.hs` has a ledger row with a status

## Normalization decision

- [ ] Whitespace rule decided, implemented in
      [`../../probe/normalize.py`](../../probe/normalize.py) as a tested function
      — *accept:* documented in `reference/generated-sql.md`; no case-by-case
        allowances anywhere

## query_builder.py — plain reads

- [ ] Select list, `FROM`, quoting
- [ ] `WHERE` from the logic tree, all four operator families
- [ ] `ORDER BY` with direction and nulls placement
- [ ] `LIMIT` / `OFFSET`
      — *accept:* SQL-text parity for a dozen plain reads before touching `LATERAL`

## query_builder.py — embedding

- [ ] One-level M2O embed
- [ ] One-level O2M embed with `json_agg`
      — *accept:* the two differ, per upstream, and both match textually
- [ ] `COALESCE` so an empty embed is `[]`, not `null`
      — *accept:* a corpus case asserts the response shape
- [ ] Alias generation matching upstream's derivation
      — *accept:* read from source, not invented; a test pins the generated names
- [ ] Recursive embedding, arbitrary depth
      — *accept:* the 3-level case from phase 4 is text-identical
- [ ] `!inner` as a different join, not a filter
- [ ] Spread embeds
- [ ] Aggregates on embedded nodes
- [ ] Filters on embedded nodes
- [ ] `ORDER BY` on embedded columns

## Mutations

- [ ] Insert, single and bulk
- [ ] Update
- [ ] Delete
- [ ] Upsert with `ON CONFLICT`, conflict target from the plan
- [ ] `RETURNING` gated on `Prefer: return=`
- [ ] `max-affected` handling
      — *accept:* text parity per mutation kind

## RPC

- [ ] `main_call` for both argument modes
- [ ] `SETOF`, scalar, and row returns

## pre_query.py

- [ ] `tx_var_query` — the GUCs, in upstream's order
      — *accept:* produced for **every** request; phase 6 consumes it
- [ ] `pre_req_query` when configured

## statements.py and __init__.py

- [ ] Final assembly: main read, main write, main call
- [ ] `MainQuery` with all five fields, upstream's shape preserved
      — *accept:* `openapi` triple present with content deferred to phase 7,
        `explain` present for `count=estimated`
- [ ] `main_query` is pure — no I/O
      — *accept:* a test constructs it with no database available

## Verify

- [ ] `probe run corpus/phase-5/` — **SQL-text parity**, not row parity
- [ ] `probe run --all` green for phases 0–4
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/embedding-as-lateral-json.md` — **diagram mandatory**,
      `In PostgREST`
- [ ] `explanation/one-statement-per-request.md`
- [ ] `explanation/escaping-is-the-security-boundary.md` — with the complete
      non-parameterisable list
- [ ] `reference/fragments.md` — **ledger**, every fragment, port status
- [ ] `reference/generated-sql.md` — annotated canonical SQL per action, plus the
      whitespace rule
- [ ] `how-to/diff-generated-sql.md`
- [ ] `tutorials/predict-the-sql.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)

## Contribution track — available from this phase

- [ ] Any quarantined divergence minimized into a reproducer
      ([`../../probe/corpus/quarantine/README.md`](../../probe/corpus/quarantine/README.md))
      — *accept:* written by you, unaided, per [`../../PLAN.md`](../../PLAN.md) §8
