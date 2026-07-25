# docs — response

**Phase:** 7 · **Study folder:** [`../../modules/response/`](../../modules/response/)

## Source of truth

- [`src/PostgREST/Response.hs`](../../../src/PostgREST/Response.hs)
- [`src/PostgREST/Response/OpenAPI.hs`](../../../src/PostgREST/Response/OpenAPI.hs)
- [`src/PostgREST/Response/GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs)
- [`src/PostgREST/Response/Performance.hs`](../../../src/PostgREST/Response/Performance.hs)
- [`src/PostgREST/MediaType.hs`](../../../src/PostgREST/MediaType.hs)
- [`src/PostgREST/RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `compute-content-range-by-hand.md` | planned | The computation, worked. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `status-codes.md` | planned | Scope ledger: every status, when produced, from where. |
| `media-types.md` | planned | Scope ledger: every media type, and which assert cardinality. |
| `response-headers.md` | planned | Scope ledger: every header and what determines it. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `content-negotiation.md` | planned | The rules, including PostgREST's custom vnd.pgrst.* types. |
| `database-set-headers.md` | planned | A function shaping the HTTP response, and what that implies. |
| `what-openapi-cannot-say.md` | planned | The generated spec's limits, traced to Phase 2's inference. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
