# TOREAD — maintx

Phase 6's reading slice. Almost entirely PostgreSQL.

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/pipeline/explanation/the-seven-stages.md`](../../docs/pipeline/explanation/the-seven-stages.md)
  — you counted the statements in Phase 1 without explaining them; the count is
  your starting point.
- [`../../docs/query/explanation/the-source-cte.md`](../../docs/query/explanation/the-source-cte.md)

---

## Before reading `MainTx.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the manual on transactions and isolation levels; on
  `SET`/`SET LOCAL`/`set_config`/`current_setting`; and on `SET ROLE` and
  privilege evaluation. Read all three sections before the source — the module is
  short and its density is entirely in these features.

**Source:**
- [`MainTx.hs`](../../../src/PostgREST/MainTx.hs) — all 273 lines.
- [`Error/Types.hs:123`](../../../src/PostgREST/Error/Types.hs) — the `PgError`
  declaration only, for the `Authenticated` flag.

---

## Before the RLS experiment (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: PostgreSQL manual on row security policies — the whole chapter. It
  is short and this experiment depends on all of it, including the distinction
  between `USING` and `WITH CHECK`.

**External:**
- postgrest.org — the authorization and RLS pages. Read after forming your model;
  they document the intended usage pattern, which is useful context but not the
  mechanism.

**From this repository:**
- [`test/spec/fixtures/`](../../../test/spec/fixtures/) — `grep` for `POLICY`.
  Upstream's own policy examples are worth reading before writing your own.

---

## Before the isolation work (stage 4)

**From [`../../READING.md`](../../READING.md):**
- *Level 1*: the manual on `pg_db_role_setting` and on `ALTER ROLE … SET`.

**Source:**
- [`Config/Database.hs`](../../../src/PostgREST/Config/Database.hs) — where role
  settings are queried. You will study this module properly in Phase 9; read only
  the settings query now.

---

## Before the failure-condition probes (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 2 — HTTP*: RFC 7240 again, for `Prefer` semantics — specifically that a
  preference is a request, not a command, and what that implies for
  `max-affected`.

**Your own earlier docs:**
- [`../../docs/apirequest/reference/prefer-header.md`](../../docs/apirequest/reference/prefer-header.md)
  — the dimensions you catalogued in Phase 3 are enforced here.

---

## Deliberately not yet

- `Auth.hs` / `Auth/Jwt.hs` — *how* the claims arrive is Phase 8. Here you only
  need that they exist and are set as a GUC.
- `Error.hs` rendering — Phase 7. You will see `PgError` constructed here and
  rendered there.
- `AppState.hs` connection management — Phase 10.

---

## Docs you will write

In [`../../docs/maintx/`](../../docs/maintx/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `one-transaction-per-request.md` | explanation | **Sequence diagram mandatory.** The envelope every request runs inside |
| `how-rls-sees-the-jwt.md` | explanation | The HTTP-to-PostgreSQL authorization bridge — the most reusable idea in the codebase |
| `request-gucs.md` | reference | Scope ledger: every GUC set, in order, with what reads it |
| `write-a-policy-that-reads-jwt-claims.md` | how-to | From your own experiment, so it is reproducible |

**`how-rls-sees-the-jwt.md` is required reading for Phase 8.** Auth makes far
more sense once you already know what the claims are *for* — which is why auth
comes after this phase rather than before it, despite running first at runtime.
