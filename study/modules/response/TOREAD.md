# TOREAD — response

Phase 7's reading slice (first half).

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/apirequest/reference/prefer-header.md`](../../docs/apirequest/reference/prefer-header.md)
- [`../../docs/maintx/explanation/one-transaction-per-request.md`](../../docs/maintx/explanation/one-transaction-per-request.md)
  — the failure checks that produce several of these statuses.

**From [`../../READING.md`](../../READING.md):**
- *Level 2 — HTTP*: RFC 9110 §15 (status codes) re-read properly. You are about
  to be scored on exactly this.

---

## Before `Response.hs` (stage 2)

**Source:**
- [`Response.hs`](../../../src/PostgREST/Response.hs) — all 302 lines.

---

## Before `RangeQuery.hs` (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 2*: RFC 9110 §14 — range requests, in full. Short, and this module
  implements it directly.

**Source:**
- [`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs).

---

## Before `MediaType.hs` (stage 4)

**From [`../../READING.md`](../../READING.md):**
- *Level 2*: RFC 9110 §8 and §12 — representations and proactive content
  negotiation, including `q` values.

**Source:**
- [`MediaType.hs`](../../../src/PostgREST/MediaType.hs).
- [`Plan/Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs) — re-read from
  Phase 4, now with the media handlers in view.
- [`SchemaCache/Routine.hs:101`](../../../src/PostgREST/SchemaCache/Routine.hs) —
  the `MediaHandler` declaration.

---

## Before the GUC-header experiment (stage 5)

**Source:**
- [`Response/GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs) — 30
  lines.

**Your own earlier docs:**
- [`../../docs/maintx/reference/request-gucs.md`](../../docs/maintx/reference/request-gucs.md)
  — you catalogued the GUCs going *in*; this is the channel coming back out.

**External:**
- postgrest.org — the pages on setting response headers and status from
  functions. Read after your own experiment works, and note any gap.

---

## Before `OpenAPI.hs` (stage 6)

**External:**
- The OpenAPI specification — enough structure to read the generated document.
  You do not need the whole spec; the paths, components, and parameters sections
  are sufficient.

**Your own earlier docs:**
- [`../../docs/schemacache/reference/cache-fields.md`](../../docs/schemacache/reference/cache-fields.md)
  — the spec can only describe what the cache holds, and the correspondence is
  worth checking field by field.

---

## Deliberately not yet

- `Error.hs` — the other half of Phase 7, with its own predictions. Study
  [`../error/`](../error/) after this half, not alongside it: mixing them makes
  the scored predictions ambiguous.

---

## Docs you will write

In [`../../docs/response/`](../../docs/response/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `content-negotiation.md` | explanation | The rules including PostgREST's custom types |
| `database-set-headers.md` | explanation | A function shaping the HTTP response — striking design, real security implications |
| `what-openapi-cannot-say.md` | explanation | The spec's limits, traced to Phase 2's inference |
| `status-codes.md` | reference | Scope ledger: every status, when, from where |
| `media-types.md` | reference | Scope ledger: every type, and which assert cardinality |
| `response-headers.md` | reference | Scope ledger: every header and what determines it |
| `compute-content-range-by-hand.md` | how-to | The computation, worked |
