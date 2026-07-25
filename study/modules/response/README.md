# response — the contract clients depend on

**Covers:** [`Response/OpenAPI.hs`](../../../src/PostgREST/Response/OpenAPI.hs) (454) ·
[`Response.hs`](../../../src/PostgREST/Response.hs) (302) ·
[`MediaType.hs`](../../../src/PostgREST/MediaType.hs) (209) ·
[`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs) (121) ·
[`Performance.hs`](../../../src/PostgREST/Response/Performance.hs) (38) ·
[`GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs) (30) — 1,154 LOC
**Phase:** 7

Where a decoded database result becomes an HTTP response. This is the module
whose output clients actually couple to: status codes, `Content-Range`,
`Preference-Applied`, `Location`, content negotiation, and the OpenAPI document.

Everything here is *contract*. A change in this module breaks users in a way a
change in `Plan.hs` usually does not.

---

## What each file is for

| File | Role | Note |
|---|---|---|
| `Response.hs` | result → status, headers, body | The core. Read first |
| `MediaType.hs` | the media-type enum and negotiation | Larger than expected — PostgREST's custom `vnd.pgrst.*` types live here |
| `RangeQuery.hs` | `Range` header → limit/offset; `Content-Range` out | Both directions. 206/416 semantics |
| `OpenAPI.hs` | the generated spec | Largest file; reads the schema cache directly |
| `GucHeader.hs` | headers set by database functions | 30 lines, disproportionately interesting |
| `Performance.hs` | `Server-Timing` and plan output | Ties to `TimeIt.hs` and `EXPLAIN` |

---

## Key concepts

**Database functions can set response headers.** `GucHeader.hs` decodes a GUC
containing a JSON array of `{"Name": "value"}` and applies it to the response —
and a similar mechanism can set the status code. This means *the database can
shape the HTTP response*, which is a striking amount of control to hand to SQL,
and it is how redirects and custom caching headers are implemented in PostgREST
applications.

**`Content-Range` is computed, not echoed.** `RangeQuery.hs` runs in both
directions: parsing an incoming `Range` into limit/offset, and computing the
outgoing `Content-Range` from the result set and the count. When `count=` was not
requested, the total is `*` — the header is honest about what it does not know.

**Media types are a closed enum, plus handlers.** `MediaType.hs` defines the
types PostgREST knows, including `application/vnd.pgrst.object+json` (exactly one
row) and `application/vnd.pgrst.plan` (the query plan). Beyond the enum, the
schema cache's media handlers let *user functions* render a media type — which is
why the response module depends on Phase 2.

**OpenAPI is generated from the schema cache**, so its accuracy is bounded by
what Phase 2 discovered. If a relationship is not inferred, it is not in the
spec.

**`Preference-Applied` is how clients detect support.** A preference that was not
applied is silently absent rather than rejected. Clients read the echo.

---

## Traps

- **Assuming status codes come from one place.** They come from the plan, the
  result, the `Prefer` handling, and possibly a GUC set by a function. Find all
  the sources before theorizing.
- **Treating 206 as an error case.** It is the normal response to a satisfiable
  partial range. 416 is the error.
- **Missing that `HEAD` is not just `GET` without a body.** Check how it is
  handled and whether the body is computed and discarded.
- **Reading `OpenAPI.hs` before `Response.hs`.** It is the largest file and the
  least connected to the pipeline. Leave it for last.
- **Ignoring `GucHeader.hs` because it is 30 lines.** It is one of the most
  interesting design decisions in the codebase per line.
- **Assuming `Location` on `POST` always appears.** It depends on the primary
  key being known and on `Prefer`. Probe it.

---

## Docs

[`../../docs/response/`](../../docs/response/)
