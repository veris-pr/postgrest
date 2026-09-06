# docs — auth

**Phase:** 8 · **Study folder:** [`../../modules/auth/`](../../modules/auth/)

## Source of truth

- [`src/PostgREST/Auth.hs`](../../../src/PostgREST/Auth.hs)
- [`src/PostgREST/Auth/Jwt.hs`](../../../src/PostgREST/Auth/Jwt.hs)
- [`src/PostgREST/Auth/JwtCache.hs`](../../../src/PostgREST/Auth/JwtCache.hs)
- [`src/PostgREST/Auth/Types.hs`](../../../src/PostgREST/Auth/Types.hs)
- [`src/PostgREST/Config/JSPath.hs`](../../../src/PostgREST/Config/JSPath.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `use-a-nested-role-claim.md` | planned | JSPath role resolution against a real provider token shape. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `claims.md` | planned | Scope ledger: every claim read or validated. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `jwt-to-role.md` | planned | Header to claims to role to GUC. **Diagram mandatory.** |
| `why-the-jwt-cache-is-safe.md` | planned | The invalidation invariant and what breaks without it. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
