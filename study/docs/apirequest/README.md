# docs — apirequest

**Phase:** 3 · **Study folder:** [`../../modules/apirequest/`](../../modules/apirequest/)

## Source of truth

- [`src/PostgREST/ApiRequest/QueryParams.hs`](../../../src/PostgREST/ApiRequest/QueryParams.hs)
- [`src/PostgREST/ApiRequest/Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs)
- [`src/PostgREST/ApiRequest/Preferences.hs`](../../../src/PostgREST/ApiRequest/Preferences.hs)
- [`src/PostgREST/ApiRequest/Payload.hs`](../../../src/PostgREST/ApiRequest/Payload.hs)
- [`src/PostgREST/ApiRequest.hs`](../../../src/PostgREST/ApiRequest.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

None planned for this module.

### reference

| Doc | Status | Abstract |
|---|---|---|
| `query-grammar.md` | planned | **The phase's main artifact.** The grammar, as a scope ledger. |
| `operators.md` | planned | Scope ledger: every operator and its URL token. |
| `prefer-header.md` | planned | Scope ledger: every Prefer dimension and whether it is echoed. |
| `select-modifiers.md` | planned | Scope ledger: casts, aliases, hints, spreads, aggregates, JSON ops. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `parse-versus-resolve.md` | planned | The stage boundary; answers most “why this error code” questions. |
| `why-a-hand-written-parser.md` | planned | The trade against a generated parser, evidenced by error quality. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
