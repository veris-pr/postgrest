# HOWTO — response

Phase 7, shared with [`error`](../error/HOWTO.md). Gate:
[`PREREQUISITES.md`](PREREQUISITES.md) · Reading: [`TOREAD.md`](TOREAD.md) ·
Checklist: [`TODO.md`](TODO.md)

Build [`error`](../error/HOWTO.md) **first** — the error types are referenced
throughout the success path.

Partly delegable: mechanical status/header cases once the shape exists. Not the
`Content-Range` logic.

---

## 0. Predict — this one is the phase's milestone

Write down, for **20 edge cases**, the full status line and headers you expect. Before
reading `Response.hs`. Include at minimum:

- `GET` returning 0 rows, plural and singular
- `GET` with `Range: 0-9` over 5 rows, over 50 rows, and `Range: 100-` over 5
- `POST` with `Prefer: return=representation` and without
- `POST` bulk
- `PATCH` matching 0 rows, and matching 3
- `DELETE` with and without `return=representation`
- `Prefer: count=exact` versus `count=none`
- `Accept: application/vnd.pgrst.object+json` over 0, 1, and 2 rows
- `OPTIONS`, and the root endpoint
- a function setting `response.status` from SQL

Score yourself after §5. **≥90% is the phase's exit criterion**, and it only means
something if the predictions were written first.

## 1. `guc_header.py`

Small, and the most surprising thing in the module. Decode `response.headers` and
`response.status` from the transaction's GUCs.

*Verify:* a SQL function sets a custom header and a 201; both appear.

*Gotcha:* malformed GUC JSON has defined behaviour — read it rather than assuming it
errors.

## 2. `performance.py`

`Server-Timing` from the five timings, only when enabled.

*Verify:* header present when enabled, absent when not, with all five metrics named.
Values will not match the binary's — that is what `normalize.py` drops.

## 3. `__init__.py` — status first, then headers, then body

Do them in that order and verify each: status is the coarsest signal and the easiest to
compare.

*Gotcha:* write statuses depend on `Prefer: return=`. 201 with a representation, 204
without, plus `Location`.

## 4. `Content-Range` — the hard part

Four cases, distinct answers: empty, partial, full, unsatisfiable. Phase 3's
`range_query.py` computed the range; here it is rendered alongside the actual row
count and `Prefer: count=`.

*Verify:* one corpus case per case, plus 206-versus-200 and 416, all against the
binary.

## 5. Score your predictions

Take §0's twenty and run them. Record the score in
`how-to/predict-status-and-headers.md` — including the ones you got wrong, which are
the useful half.

## 6. `Content-Location`, `Preference-Applied`, singular responses

*Gotcha:* `Preference-Applied` echoes what was *honoured*, not what was sent. A
preference that was ignored must be absent.

*Gotcha:* singular responses change status **and** body shape for the same query. Test
0, 1, and 2 rows.

## 7. `openapi.py`

454 lines. Defer it within the phase if the rest is dragging — but record the deferral
in `reference/openapi-output.md` as `planned`, never as a silent gap.

*Gotcha:* property order comes from the catalog's column order. If OpenAPI output
diverges in ordering, the bug is in phase 2.

## 8. Documentation

- `explanation/the-contract-surface.md`
- `explanation/sql-can-set-headers.md`
- `reference/status-codes.md` — ledger
- `reference/response-headers.md` — ledger
- `reference/openapi-output.md`
- `how-to/predict-status-and-headers.md` — includes your score
- `tutorials/make-sql-set-a-header.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 7:

- every PGRST code in [`error`](../error/README.md)'s ledger has a status
- `Content-Range` correct for empty, partial, full, and out-of-range
- response GUCs set both status and headers
- **20 predicted edge cases, ≥90%, with the predictions recorded**

## Gotchas worth a day each

**Header comparison order.** Decide once whether your normalizer compares header order,
implement it as a tested function, and document it. Deciding case by case produces a
comparison that permits real differences.

**`Content-Range` intuition is unreliable.** Most people get empty and full right and
partial and unsatisfiable wrong. Read `RangeQuery.hs` and the RFC rather than reasoning
it out.

**Do not let OpenAPI eat the phase.** It is 454 lines of document generation and the
least conceptually interesting part. Defer it explicitly if needed; the ledger makes
that honest.

**Phase 2's column order surfaces here for the third time** — in CSV output and in
OpenAPI properties. If either diverges in ordering, fix the cache, not the renderer.
