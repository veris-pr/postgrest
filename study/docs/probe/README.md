# docs — probe

**Phase:** 0 · **Study folder:** [`../../probe/`](../../probe/)

## Source of truth

- *(no PostgREST counterpart — the harness itself)*

## Planned docs

Status is `planned` until written, then `written` with the commit it was
synced against. Nothing here is complete until its module's phase closes.

### tutorials

None planned. Tutorials are written last, after the module stops
surprising you — see [`tutorials/HOWTO.md`](tutorials/HOWTO.md).

### how-to

| Doc | Status | Abstract |
|---|---|---|
| `add-a-prediction.md` | planned | Writing, running, and scoring a new prediction end to end. |

### reference

| Doc | Status | Abstract |
|---|---|---|
| `verdicts.md` | planned | Scope ledger: all five verdicts, each with the action it implies. |
| `normalization-rules.md` | planned | Scope ledger: every normalization rule and why that field is volatile. |

### explanation

| Doc | Status | Abstract |
|---|---|---|
| `predict-then-check.md` | planned | Why a written prediction measures understanding and reading does not. |

## Writing rules

Each quadrant folder has its own `HOWTO.md` with the rules for that kind of
document. Two house rules apply everywhere:

1. **Explanation docs end with an “In PostgREST” section** — source links,
   what was faithful, what was special-cased, and what surprised you.
2. **Catalog-style references are scope ledgers** — every item marked
   `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
