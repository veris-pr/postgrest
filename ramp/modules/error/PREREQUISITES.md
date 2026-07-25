# PREREQUISITES — error (phase 7)

Unaided, before phase 7 opens. Shared phase with
[`response`](../response/PREREQUISITES.md); this module is built first.

---

## Working prerequisites

- [ ] **Phase 6 green.** GUC ledger complete; RLS behaves identically; `PgError`'s
      inputs exist.
- [ ] **Phase 3's parse errors carry position information.** If they do not,
      `PGRST1xx` message parity is impossible and the fix belongs in phase 3, not here.
- [ ] Phase 2's schema cache can produce candidate lists — the 300 hint depends on it.
- [ ] `probe run --all` green for phases 0–6.

## Postgres errors

- [ ] You can explain what a SQLSTATE is and what its five characters encode.
      → [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface),
      PostgreSQL manual on Error Codes
- [ ] You can name the SQLSTATE class for unique violation, foreign key violation, and
      insufficient privilege. → level 2
- [ ] You can `RAISE` an exception from a PL/pgSQL function with a custom message,
      detail, hint, and SQLSTATE. → level 2
- [ ] You can explain what error a query gets when RLS denies every row, versus when the
      table does not exist. → [level 5](../../READING.md#level-5--transactions-roles-and-row-level-security)

## HTTP

- [ ] You can explain the difference between 401 and 403, and when each is correct.
      → [level 6](../../READING.md#level-6--http-as-a-contract)
- [ ] You can explain 409, 404, 400, and 406 well enough to say which applies to a given
      failure. → level 6
- [ ] You can explain what `WWW-Authenticate` is for. → level 6
- [ ] You can explain why an error response's body shape should be stable across
      failure kinds.

## Security and information disclosure

- [ ] You can explain why an error message might reveal too much, and give an example of
      a message that leaks schema information to an unauthenticated caller.
      → [security thinking, level 5 + level 7](../../READING.md)
- [ ] You can explain why the detail exposed should differ for an authenticated versus an
      anonymous request — **before** reading upstream's answer.

## Reading Haskell

- [ ] You can read a 700-line module that is mostly one large function mapping a sum type
      to output, and turn it into a table.
      → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read a Haskell sum type with 40+ constructors and use it as a checklist.
      → level 1

## Concepts specific to this module

- [ ] You can explain why an error hint is a design commitment rather than a nicety, and
      name a hint that would genuinely change what a user does next.
- [ ] You can explain why mirroring upstream's error class hierarchy makes divergence
      reports better than comparing strings would.
- [ ] You can explain why error *message text* is parity surface and not decoration.

## Scaffold docs you must have read

- [ ] `docs/apirequest/explanation/parse-versus-resolve.md` — the `PGRST1xx` versus
      `PGRST2xx` split is exactly that line.
- [ ] `docs/plan/explanation/disambiguation.md` — **required.** The 300 and its hint are
      specified there.
- [ ] `docs/maintx/reference/transaction-variables.md` — where `PgError` comes from.

---

## If several boxes are unchecked

The Postgres-errors section is quick. The one to take seriously is the
information-disclosure box: this phase implements a rule about what an unauthenticated
caller is allowed to learn from a failure, and implementing that rule without
understanding it is how a port ends up more permissive than the thing it copied.
