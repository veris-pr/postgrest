# response

**Ports:** [`Response.hs`](../../../src/PostgREST/Response.hs) (302) ·
[`OpenAPI.hs`](../../../src/PostgREST/Response/OpenAPI.hs) (454) ·
[`GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs) ·
[`Performance.hs`](../../../src/PostgREST/Response/Performance.hs)
**Phase:** 7 (shared with [`error`](../error/README.md)) ·
**Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/response/README.md`](../../docs/response/README.md)

---

## What this module is

Stage 6: `DbResult` becomes `PgrstResponse` — a status, a header list, and a body.

**Status and headers are the API.** Client libraries branch on them, caches respect
them, and users depend on them. "Roughly the right status" is not parity, which is why
this phase's milestone is predicting 20 edge cases and beating 90%.

This module and [`error`](../error/README.md) share phase 7 because they are the same
surface seen from the success and failure sides.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`guc_header.py`](../../pyrest/response/guc_header.py) | `GucHeader.hs` | SQL-set headers and status. Small, and surprising |
| [`performance.py`](../../pyrest/response/performance.py) | `Performance.hs` | `Server-Timing` from the five phase timings |
| [`__init__.py`](../../pyrest/response/__init__.py) | `Response.hs` | `action_response` — the bulk |
| [`openapi.py`](../../pyrest/response/openapi.py) | `OpenAPI.hs` | 454 lines. May be deferred **within** the phase — if so, say so in the ledger |

## Key concepts to carry over

**SQL can set headers and the response status.** A function can
`set_config('response.headers', '[{"X-Thing":"v"}]', true)` and
`set_config('response.status', '201', true)`, and the server honours both. This is one
of PostgREST's more surprising features and it inverts the usual direction of control
— the database reaches out and changes the HTTP response.

**`Content-Range` is harder than it looks.** It depends on the returned row count, the
requested range, and `Prefer: count=`. The four cases — empty, partial, full,
unsatisfiable — have distinct correct answers, and most people's intuition is right
about two of them. Phase 3's `range_query.py` computed this; here it is rendered.

**`Content-Location` on writes** carries the location of the created resource, derived
from the primary key and the request.

**`Preference-Applied` echoes which preferences were honoured** — not which were sent.
A preference that was ignored must not be echoed.

**`Server-Timing` is conditional** on `configServerTimingEnabled`, and carries all five
timings from [`App.hs`](../../../src/PostgREST/App.hs): jwt, parse, plan, transaction,
response.

**Singular responses differ.** `Accept: application/vnd.pgrst.object+json` makes zero
rows a 406 rather than an empty array, and multiple rows an error. Different status
*and* different body for the same query.

## Parity traps

- **Status on writes depends on `Prefer: return=`.** 201 with a representation, 204
  without. Plus `Location`.
- **Empty result is not always 200.** Depends on singular-vs-plural, method, and
  preferences.
- **206 versus 200** depends on whether the range was partial, not on whether a range
  was requested.
- **416** for an unsatisfiable range, with a `Content-Range` of its own form.
- **Header ordering.** Upstream appends in a specific order in `toWaiResponse`
  ([`App.hs:252`](../../../src/PostgREST/App.hs)). Decide whether your normalizer
  compares order, and document the decision rather than leaving it implicit.
- **`Content-Type` carries the charset** and must match exactly, including the
  vendor media types.
- **GUC headers merge with computed headers**, and the precedence when they collide is
  defined — read it.
- **OpenAPI output is large and order-sensitive.** Property order comes from the
  catalog's column order, which is phase 2's `attnum` ordering surfacing a third time.
- **`OPTIONS` and the root endpoint** are `NoDb` plans and produce responses without a
  transaction.

## Deliberately deferred

| Thing | To |
|---|---|
| `Server-Timing`'s *timings* being real rather than plausible | phase 11 |
| Response observations (`ResponseObs`) | phase 11 |
| ETag / `Cache-Control` via `Cache/Sieve.hs` | phase 10 |
