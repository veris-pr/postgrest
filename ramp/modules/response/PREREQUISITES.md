# PREREQUISITES — response (phase 7)

Unaided, before phase 7 opens. Shared phase with [`error`](../error/PREREQUISITES.md);
that module is built first.

---

## Working prerequisites

- [ ] **Phase 6 green.** GUC ledger complete and correctly ordered; `tx=rollback`
      leaves no trace; an RLS policy behaves identically against both servers.
- [ ] Phase 3's `range_query.py` computes `Content-Range` — this module renders it.
- [ ] Phase 2's column order is reliable — it surfaces here in CSV and OpenAPI.
- [ ] `probe run --all` green for phases 0–6.

## HTTP — the real gate

- [ ] You can state, unaided, what `Content-Range` should be for an **empty**, a
      **partial**, a **full**, and an **out-of-range** result.
      → [level 6](../../READING.md#level-6--http-as-a-contract)
- [ ] You can explain when a server returns 206 rather than 200, and that it depends on
      partiality rather than on a range having been requested. → level 6
- [ ] You can explain 416 and what `Content-Range` accompanies it. → level 6
- [ ] You can explain when 201 versus 200 versus 204 is correct on a write, and what
      `Location` must contain. → level 6
- [ ] You can explain what `Vary` is for and why this server sets
      `Accept, Prefer, Range`. → level 6
- [ ] You can explain `Content-Type` charset parameters and vendor media types
      (`application/vnd.…+json`). → level 6
- [ ] You can explain `Preference-Applied` and why echoing an *ignored* preference is
      wrong. → level 6, RFC 7240 territory

## Reading Haskell

- [ ] You can read a large `case`/guard cascade producing different outputs per
      condition, and turn it into a decision table.
      → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read `aeson` encoding code well enough to know the JSON shape produced.
      → level 1

## Concepts specific to this module

- [ ] You can explain why status and headers are "the API" as much as the body is —
      name two things a client does that depend only on them.
- [ ] You can explain what it means for the **database** to set an HTTP header, and why
      a project would offer that.
- [ ] You can explain what a singular response is and why it changes both status and
      body shape.
- [ ] You can explain why OpenAPI property order is not arbitrary.

## Scaffold docs you must have read

- [ ] `docs/maintx/reference/transaction-variables.md` — `response.headers` and
      `response.status` are GUCs you already catalogued.
- [ ] `docs/apirequest/reference/prefer-header.md` — **required.** Half this module's
      behaviour is driven by `Prefer`.
- [ ] `docs/schemacache/reference/cache-contents.md` — column order, for CSV and
      OpenAPI.
- [ ] `docs/probe/reference/verdicts.md` — this phase compares headers closely, so the
      normalization rules matter more than before.

---

## If several boxes are unchecked

The `Content-Range` boxes are the ones to close properly, and reading the RFC beats
reasoning it out — most people's intuition is correct for two of the four cases and
confidently wrong about the other two. Closing them first also makes the twenty-case
prediction exercise a real measurement rather than a guessing game.
