# docs — maintx

**Phase:** 6 · **Study folder:** [`../../modules/maintx/`](../../modules/maintx/)

## Source of truth

- [`src/PostgREST/MainTx.hs`](../../../src/PostgREST/MainTx.hs)

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `write-a-policy-that-reads-jwt-claims.md` | planned | From your own working experiment. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `request-gucs.md` | planned | Scope ledger: every GUC set, in order, with what reads it. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `one-transaction-per-request.md` | planned | The envelope every request runs inside. **Sequence diagram mandatory.** |
| `how-rls-sees-the-jwt.md` | planned | The HTTP-to-PostgreSQL authorization bridge. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
