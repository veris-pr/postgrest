# HOWTO — study the transaction

Phase 6. Short module, high-value experiments. Most of the learning here comes
from **breaking things deliberately** and watching what fails.

---

## 1. Predict the statement sequence

Before reading. For one `GET /projects?id=eq.1` as an authenticated user, list
every statement PostgreSQL will receive, in order, from `BEGIN` to `COMMIT`.

You counted these in Phase 1 without explaining them. Now explain them.

**Verify:** `probe trace` and compare. Getting the *order* right is harder than
getting the set right, and the order is the interesting part.

---

## 2. Read `MainTx.hs` top to bottom

273 lines — the whole thing in one sitting, unlike every other module in this
study. Follow `mainTx` (`:91`) down through `actionResult` (`:117`).

**Verify:** you can list the GUCs set per request, in order, unaided.

---

## 3. Make RLS see the JWT — then break it

The central experiment of the phase.

1. Write a row-security policy that reads
   `current_setting('request.jwt.claims', true)`.
2. Request with a token whose claims satisfy it. Confirm rows come back.
3. Request with a token that does not. Confirm they do not.
4. Now break it deliberately: use a claim name the policy does not expect, or a
   role without the policy applied, and predict the outcome first.

**Verify:** you can explain, unaided, the full path from `Authorization:` header
to a value visible inside a policy.

**Gotcha:** `current_setting(…, true)` with the missing-ok flag behaves very
differently from without it. Try both — the failure mode of the strict form is
instructive and is a real source of user confusion.

---

## 4. Study isolation-level precedence

Three sources: global config, per-role settings, per-function settings.

**Predict the precedence before reading `planIsoLvl` (`:110`).** Then set the
same option at two levels at once and check.

**Verify:** you can state the precedence rules unaided.

---

## 5. Probe the failure conditions

`failPut`, `failNotSingular`, `failExceedsMaxAffectedPref` — one probe each,
predicting the status code and whether the transaction aborts:

- `PUT` that does not match its filter
- `Accept: application/vnd.pgrst.object+json` returning zero or many rows
- `DELETE` with `Prefer: max-affected=1` matching several rows

**Verify:** a reproducing request per condition.

**Gotcha:** these run *after* the statement. The work is done and then thrown
away. That is a deliberate trade — work out what the alternative would have cost.

---

## 6. Study read-only mode and volatility

`planTxMode` (`:106`). Call a `VOLATILE` function via `GET` and predict what
happens. Then via `POST`.

**Verify:** you can connect `FuncVolatility` (Phase 2) → `InvokeMethod` (Phase 3)
→ `planTxMode` (here) in one sentence.

---

## 7. Confirm `tx=rollback`

Mutate with `Prefer: tx=rollback`; confirm nothing persisted and that the
response still shows the representation.

**Verify:** you can explain how a response can describe a write that was rolled
back — and why that is useful rather than dishonest.

---

## 8. Document

- `one-transaction-per-request.md` — **sequence diagram mandatory**: HTTP request
  through `BEGIN`, GUCs, statement, checks, `COMMIT`.
- `how-rls-sees-the-jwt.md` — the whole bridge, with the working policy from
  step 3.

---

## Done when

- You list the per-request GUCs in order, unaided.
- You explain why `SET LOCAL role` rather than per-user connections, including
  what breaks with a connection pool otherwise.
- You demonstrate a policy that denies, and explain precisely why.
- You state the isolation-level precedence rules.
- You have a reproducing request for each failure condition.
- Both docs are written, with the sequence diagram.

---

## Gotchas

- **`SET LOCAL` versus `SET`.** The difference is the whole safety argument.
  Be able to state it.
- **GUC ordering matters.** Break it on purpose once.
- **`current_setting` strict vs missing-ok** behave differently. Try both.
- **Failure checks run after the work.** Not a bug.
- **`PgError` carries an `Authenticated` flag** — the same database error renders
  differently for anonymous callers. Probe both and note the difference; it is
  deliberate information hiding.
- **Do not test RLS against the io fixture's main tables** without care — you
  will confuse yourself later when unrelated probes behave oddly. Make your own
  table for policy experiments.
