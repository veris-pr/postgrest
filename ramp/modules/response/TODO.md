# TODO — response

Phase 7, shared with [`error`](../error/TODO.md). **Build `error` first.**

Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the same commit.

Delegable: mechanical status and header cases once the shape exists. **Not**
`Content-Range`.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 6 green: GUC ledger complete and ordered, rollback leaves no trace, RLS
      behaves identically
- [ ] [`../error/TODO.md`](../error/TODO.md)'s types are built — this module references
      them
- [ ] `probe run --all` green for phases 0–6

## Predict — the phase milestone

- [ ] Twenty edge cases with full status line and headers, committed before reading
      `Response.hs`
      — *accept:* covers the list in [`HOWTO.md`](HOWTO.md) §0; committed with a
        timestamp before any source-reading commit
- [ ] Scored after §5, with wrong answers annotated
      — *accept:* **≥90%**, recorded in `how-to/predict-status-and-headers.md`

## guc_header.py

- [ ] Decode `response.headers` from the transaction GUCs + tests
- [ ] Decode `response.status` + tests
- [ ] Malformed GUC JSON behaves as upstream's does
      — *accept:* behaviour read from source, not assumed; a case pins it
- [ ] Precedence when a GUC header collides with a computed one
      — *accept:* rule read from source and documented

## performance.py

- [ ] `Server-Timing` with all five metrics, only when enabled
      — *accept:* present/absent per config; metric names match; values dropped by
        `normalize.py`

## __init__.py — status

- [ ] `GET` 200, and 206 when the range is partial
      — *accept:* 206 depends on partiality, not on a range being requested
- [ ] 416 for an unsatisfiable range
- [ ] Write statuses: 201 with `return=representation`, 204 without, plus `Location`
- [ ] `PATCH`/`DELETE` matching zero rows
- [ ] Singular (`application/vnd.pgrst.object+json`) over 0, 1, and 2 rows
      — *accept:* status **and** body shape differ; all three tested

## __init__.py — Content-Range — not delegable

- [ ] Empty result
- [ ] Partial result
- [ ] Full result
- [ ] Unsatisfiable range
      — *accept:* one corpus case each, all matching the binary; derived from phase 3's
        `range_query.py`, not recomputed
- [ ] Interaction with `Prefer: count=` — `none`, `exact`, `planned`, `estimated`

## __init__.py — headers and body

- [ ] `Content-Location` on writes, derived from the primary key
- [ ] `Preference-Applied` echoing only **honoured** preferences
      — *accept:* a test sends an ignored preference and asserts it is absent
- [ ] `Content-Type` including charset, and every vendor media type
- [ ] CSV output, with column order from the catalog
      — *accept:* order matches the binary; a divergence here is a phase-2 bug
- [ ] Header ordering decision implemented in
      [`../../probe/normalize.py`](../../probe/normalize.py) as a tested function
      — *accept:* documented in `reference/response-headers.md`
- [ ] `NoDb` responses: `OPTIONS` and the root endpoint, without a transaction

## openapi.py

- [ ] Document skeleton: info, host, basePath, schemes
- [ ] Paths from tables and views
- [ ] Definitions from columns, in catalog order
      — *accept:* property order matches the binary
- [ ] Paths from routines
- [ ] Security definitions
- [ ] Proxy URI handling (`Config/Proxy.hs` feeds this)
- [ ] If deferred: recorded in `reference/openapi-output.md` as `planned (phase 7)`
      — *accept:* **explicit**, never a silent gap

## Verify

- [ ] `probe run corpus/phase-7/` green
- [ ] `probe run --all` green for phases 0–6
- [ ] Upstream's OpenAPI io tests pass, or their deferral is recorded
- [ ] `ruff check`, `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/the-contract-surface.md` — with `In PostgREST`
- [ ] `explanation/sql-can-set-headers.md`
- [ ] `reference/status-codes.md` — **ledger**, every status and its condition
- [ ] `reference/response-headers.md` — **ledger**, every header, source, port status,
      plus the ordering rule
- [ ] `reference/openapi-output.md`
- [ ] `how-to/predict-status-and-headers.md` — **including your score**
- [ ] `tutorials/make-sql-set-a-header.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)

## Contribution track

- [ ] Any error hint you found unhelpful while reading every error path is written up
      as a candidate improvement
      — *accept:* hand-written, per [`../../PLAN.md`](../../PLAN.md) §8
