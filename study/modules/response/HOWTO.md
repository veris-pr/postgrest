# HOWTO — study the response

Phase 7, first half (the second half is [`../error/`](../error/)). This phase is
scored: **20 edge cases, ≥90% predicted correctly.**

---

## 1. Predict 20 edge cases

Before reading. For each: status, and every response header you expect.

```
GET  /projects                                        (no params)
GET  /projects?limit=2
GET  /projects  with Range: 0-1
GET  /projects  with Range: 999-1999                  (beyond the end)
GET  /projects?select=id  with Prefer: count=exact
GET  /projects?id=eq.999999                           (no rows)
GET  /projects?id=eq.1  with Accept: application/vnd.pgrst.object+json
GET  /projects          with Accept: application/vnd.pgrst.object+json   (many rows)
GET  /projects          with Accept: text/csv
GET  /projects          with Accept: application/xml
HEAD /projects
POST /projects          with Prefer: return=representation
POST /projects          with Prefer: return=minimal
POST /projects          (no Prefer)
PATCH /projects?id=eq.1 with Prefer: return=representation
DELETE /projects?id=eq.999999                          (matches nothing)
GET  /                                                 (the root spec)
OPTIONS /projects
GET  /projects  with Prefer: count=planned
GET  /rpc/getitemrange?min=1&max=2
```

**Commit before reading.** Score yourself honestly at the end of the phase.

---

## 2. Read `Response.hs`

302 lines. Trace how a `DbResult` becomes status, headers, and body.

**Verify:** you can list every source of a response status code. There are more
than two.

---

## 3. Read `RangeQuery.hs` in both directions

Parsing `Range` in, computing `Content-Range` out.

**Verify:** you can predict `Content-Range` for a request with and without a
count preference, including the `*` form.

**Gotcha:** limit/offset query parameters and the `Range` header both express the
same thing. Determine the interaction — you logged this as an open question in
Phase 3, and this is where it is answered.

---

## 4. Read `MediaType.hs` and probe negotiation

**Verify:** you can predict the response for `Accept: */*`,
`Accept: application/json;q=0.5, text/csv`, an unknown type, and a missing
`Accept` entirely.

**Gotcha:** `vnd.pgrst.object+json` is not just a media type — it asserts
cardinality, and violating it is a runtime failure from Phase 6's
`failNotSingular`. Media type as a *constraint* is unusual and worth writing down.

---

## 5. Study `GucHeader.hs` — write SQL that sets a header

The best experiment in this module.

1. Write a function that sets `response.headers` via `set_config`.
2. Call it and confirm the header appears.
3. Then set the status code the same way.

**Verify:** you can explain the full path from a `set_config` call inside SQL to
a header on the HTTP response.

**Gotcha:** this is genuinely powerful and genuinely dangerous — a function can
set any header. Consider what that means for a shared database, and write it down
in the explanation doc.

---

## 6. Read `OpenAPI.hs` last

454 lines, and mostly mechanical translation from the schema cache.

**Verify:** you can say which parts of the spec come from tables, from routines,
and from config — and what is missing when a relationship was not inferred in
Phase 2.

---

## 7. Score yourself and document

Re-run the 20 predictions from step 1. Below 90%, the gap names what to re-read.

- `content-negotiation.md` — the negotiation rules including the custom types.
- `status-codes.md` — scope ledger: every status, when it is produced, from where.
- `database-set-headers.md` — the GUC header mechanism, with your working example.

---

## Done when

- ≥90% on the 20 edge cases.
- You explain 206 vs 200 vs 416 unaided.
- You explain the `Range`-header/query-parameter interaction.
- You have SQL that sets a response header and a status code, and can explain the
  path.
- You can say what the OpenAPI spec cannot express and why.

---

## Gotchas

- **`Preference-Applied` omits what was not applied** — silence is the signal.
- **`Content-Range` with `*`** is not a bug; it means no count was requested.
- **CSV output has its own edge cases** — nulls, embedded resources, quoting.
  Probe them.
- **The root spec response** is a different path from every other request.
- **Do not study errors here.** [`../error/`](../error/) is the other half of the
  phase and has its own predictions.
