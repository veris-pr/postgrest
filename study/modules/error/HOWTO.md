# HOWTO — study the error taxonomy

Phase 7, second half. Deliverable: a **complete** PGRST code ledger, each entry
with a request that reproduces it.

"Complete" is the hard part and the point: an error catalogue with silent gaps is
worse than none, because it reads as exhaustive.

---

## 1. Predict the codes

Before reading. For ten failures you have already caused in earlier phases,
predict the code, the status, and which of `message`/`details`/`hint` are
populated:

```
unknown table                     (Phase 1)
malformed query string            (Phase 3)
ambiguous embed                   (Phase 4)
unknown relationship              (Phase 4)
aggregate where not allowed       (Phase 4)
vnd.pgrst.object+json, many rows  (Phase 6)
max-affected exceeded             (Phase 6)
unacceptable Accept               (Phase 7a)
unsatisfiable Range               (Phase 7a)
insert violating a check constraint
```

**The `hint` field is the interesting prediction.** Which of these offer
remediation, and what could it usefully say?

---

## 2. Read `Error/Types.hs` completely

138 lines. Enumerate every constructor of every family. This is the checklist for
the ledger; work from the types, never from the docs — the docs are the thing
most likely to have gaps.

**Verify:** you have a written list of every constructor before reading any
rendering code.

---

## 3. Walk `Error.hs` constructor by constructor

For each constructor from step 2, find its rendering: status, code, message
template, and which fields it populates.

**Verify:** every constructor in your list has a rendering recorded.

**Gotcha:** some constructors are unreachable in practice or reachable only in
odd configurations. Note them as such rather than silently omitting them — an
honest `reachable: unclear` entry is more useful than a missing row.

---

## 4. Reproduce every code

The real work, and the reason this ledger is worth more than upstream's
documentation. For each entry, find a request that produces it and add it to
`probe/corpus/phase-7/`.

**Verify:** ledger entries with no reproducing request are marked explicitly —
`no reproduction found` — not quietly dropped.

**Gotcha:** some require unusual setup (a specific constraint, a failing
function, a broken schema cache). Those are the most interesting ones, and a
reproduction that needs setup should record the setup.

---

## 5. Study the anonymous/authenticated split

Cause the same PostgreSQL error twice: once anonymously, once authenticated. Diff
the responses.

**Verify:** you can explain exactly what is withheld and why.

---

## 6. Raise a structured error from SQL

1. Write a PL/pgSQL function that `RAISE`s with a JSON detail payload.
2. Call it. Observe the API error.
3. Combine with a GUC-set status from [`../response/`](../response/).

**Verify:** you can define an application-specific error contract entirely in
SQL, and explain how it reaches the client.

---

## 7. Document

- `pgrst-codes.md` — the full scope ledger. The phase's main artifact.
- `errors-carry-remediation.md` — the design argument, with the fuzzy index as
  evidence.
- `error-body-shape.md` — the four fields and when each is populated.

---

## Done when

- Every constructor in `Error/Types.hs` appears in the ledger.
- Every ledger entry has a reproducing request, or an explicit note that none was
  found.
- You explain the anonymous/authenticated split.
- You have raised a structured error from SQL and shaped its status.
- You can explain why 713 lines of error rendering is a design choice rather than
  bloat.

---

## Gotchas

- **Message text is asserted byte-for-byte upstream.** Copy exactly; never
  paraphrase into the ledger.
- **Codes may be shared across constructors.** Do not assume a bijection.
- **`details` is sometimes structured JSON**, not a string. Check the type.
- **Some errors are produced outside this module** — Warp and the ASGI layer can
  reject a request before PostgREST sees it. Note the boundary.
- **A gap in this ledger is the failure mode.** If you cannot find a
  reproduction, say so in the row.
