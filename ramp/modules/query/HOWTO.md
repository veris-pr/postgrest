# HOWTO — query

Phase 5, the wall. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

**Not delegable.** This is the hardest part of PostgREST, it is the reason for the
project, and it is the security boundary — the exact combination a weak model gets
plausibly and subtly wrong.

---

## Before starting: the split plan

Decide now, while it is cheap, that if this phase stalls you will split it into four
slices — plain reads → embedded reads → mutations → RPC — each with the full SQL-text
gate. Writing that down now stops the alternative, which is lowering the gate at 2am
in week three.

## 0. Predict

1. Write, by hand, the SQL you believe PostgREST generates for
   `GET /projects?select=name,tasks(title)`. Complete, with quoting.
2. Where does the string `1` from `?id=eq.1` end up — inline, or as a parameter?
3. Name a position in SQL where a value **cannot** be a parameter.
4. What must an empty embedded array be, and what happens if you get it wrong?

Keep answer 1. Comparing it against the real SQL is the phase's central exercise.

## 1. `sql_fragment.py` — first, and tested before use

Nothing else may be built until this exists and is tested. Not because of build
order, but because everything downstream produces SQL through it, and retrofitting
escaping into a working builder means auditing every call site.

Order:

1. The `Fragment` type: `(text, params)`, composable, with **no** string-formatting
   API on it. Make misuse hard to express.
2. `quote_identifier` — quoted, internal quotes doubled.
3. Literal handling — always a parameter where a parameter is possible.
4. **The escaping test suite**, before any fragment that uses them.
5. Then the fragments themselves.

*Verify:* hostile identifiers — `"`, `\`, `\0`, unicode, 63+ byte names, an identifier
that is a SQL keyword — each escaped identically to upstream, one test per class.
Hypothesis over identifier strings on top of the named cases.

*Gotcha:* find every position that cannot be parameterised and enumerate it in
`reference/fragments.md`. An unlisted one is an unaudited one.

## 2. Compare your predicted SQL against the real SQL

Use `probe trace` on the request from §0. Put your hand-written SQL beside the real
output and enumerate every difference: aliases, quoting, `COALESCE`, whitespace,
join form.

*This is the highest-value hour of the phase.* It becomes
`tutorials/predict-the-sql.md` and `reference/generated-sql.md`.

## 3. Decide the whitespace normalization rule — once

Upstream uses `neat-interpolation`; its output has specific whitespace. Decide now
whether you match it exactly or normalize, implement that in
[`../../probe/normalize.py`](../../probe/normalize.py) as a tested function, and
document it.

*Gotcha:* the alternative — allowing whitespace differences case by case — degrades
into a comparison that quietly permits real differences.

## 4. `query_builder.py` — plain reads first

No embedding. Select list, `FROM`, `WHERE` from the logic tree, `ORDER BY`, `LIMIT`,
`OFFSET`.

*Verify:* SQL-text parity for a dozen plain reads before going near `LATERAL`.

## 5. One level of embedding

The `LATERAL` + `json_agg` shape, for M2O and O2M separately — they differ.

*Verify:* text parity for both directions. `COALESCE` present so an empty embed is
`[]`.

*Gotcha:* alias generation. Your aliases must match upstream's, which means reading
how they are derived, not inventing a scheme that happens to work.

## 6. Recursive embedding

Generalise to arbitrary depth. If step 5 is right, this is a smaller change than it
feels.

*Verify:* the 3-level case from phase 4, text-identical.

## 7. Embedding variants

`!inner`, spread, aggregates, filters on embedded nodes, ordering by embedded columns.
One at a time, each with a case.

## 8. Mutations

Insert, update, delete, upsert with `ON CONFLICT`, bulk writes, `RETURNING` gated on
`Prefer: return=`.

*Verify:* text parity per mutation kind; `max-affected` behaviour.

## 9. RPC

`main_call` and argument passing per the plan's argument mode.

## 10. `pre_query.py` and `statements.py`

`tx_var_query` (phase 6 executes it) and `pre_req_query`. Then final assembly into
`MainQuery`'s five fields.

*Verify:* `tx_vars` is produced for every request, including ones where it seems
pointless.

## 11. `__init__.py`

`main_query` returning `MainQuery`. Keep upstream's shape including the `openapi`
triple, whose content is phase 7.

## 12. Documentation

- `explanation/embedding-as-lateral-json.md` — **diagram mandatory**
- `explanation/one-statement-per-request.md`
- `explanation/escaping-is-the-security-boundary.md` — with the full list of
  non-parameterisable positions
- `reference/fragments.md` — ledger
- `reference/generated-sql.md` — annotated canonical SQL per action
- `how-to/diff-generated-sql.md`
- `tutorials/predict-the-sql.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 5:

- **SQL-text parity** for every `phase-5/` case — not row parity
- every fragment in the ledger has a status
- hostile identifiers escaped identically, one test per class
- **you can predict the SQL for an embedded read from the request alone**

## Gotchas worth a day each

**Do not lower the gate.** Row parity feels like success and is not. If the phase is
too big, split it; do not weaken it. This is the one place in the project where that
distinction decides whether the work was worth doing.

**Escaping first, always.** Retrofitting it means auditing every call site, and an
audit that misses one leaves a vulnerability in a codebase you will point people at.

**Whitespace will consume a day if you let it.** One rule, decided once, implemented
as a tested normalizer, documented.

**`probe trace` constantly.** Do not reason about what SQL upstream generates. Look.
The whole reason phase 0 built `trace` was to make this phase cost minutes per
question instead of hours.

**The aggregate `COALESCE` is easy to omit** and changes the response shape rather
than erroring, which means the corpus catches it and your intuition does not.

**Expect this phase to take longer than you planned even after reading this.**
Everyone does. It is not a sign of doing it wrong.
