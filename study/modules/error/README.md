# error — the PGRST taxonomy

**Covers:** [`Error.hs`](../../../src/PostgREST/Error.hs) (713) ·
[`Error/Types.hs`](../../../src/PostgREST/Error/Types.hs) (138) — 851 LOC
**Phase:** 7 (second half)

713 lines devoted to error rendering, in a 12,000-line codebase. That ratio is
the module's most important fact: **PostgREST treats error quality as a
first-class feature**, not as an afterthought. The fuzzy index in the schema
cache exists to serve this module.

Every rejection from every stage lands here and becomes a status, a body, and a
set of headers.

---

## The taxonomy

[`Error/Types.hs:30`](../../../src/PostgREST/Error/Types.hs) — the top-level
`Error` ADT branches into families that map onto the pipeline's rejection points:

| Family | Declared | Comes from |
|---|---|---|
| `ApiRequestError` | `:39` | parsing and planning — the largest family |
| `SchemaCacheError` | `:82` | relationship/routine resolution (Phase 4) |
| `JwtError` | `:92` | authentication (Phase 8) |
| `PgError` | `:123` | PostgreSQL itself (Phase 6) |

Supporting types: `QPError` (`:66`) for query-parameter failures, `RangeError`
(`:75`), `RaiseError` (`:69`) for `RAISE` from user functions,
`JwtDecodeError` (`:99`) and `JwtClaimsError` (`:109`) for the two distinct
stages of JWT failure, and `PgRaiseErrMessage`/`PgRaiseErrDetails` (`:127`,
`:134`) for structured errors raised in SQL.

**The PGRST code prefix encodes the family.** PGRST1xx from the request, PGRST2xx
from the schema cache, PGRST3xx from JWT — a client can route on the prefix
without parsing the message. Confirm the exact mapping from source rather than
trusting this sentence.

---

## Key concepts

**Errors carry remediation.** Relationship errors list the candidate
relationships. Unknown-table errors offer fuzzy-matched suggestions. This is why
`dbTablesFuzzyIndex` is a field in the schema cache — a data structure
maintained purely so that failures are useful.

**`PgError` knows whether you were authenticated** (`:123`). The same PostgreSQL
error renders differently for an anonymous caller than for an authenticated one,
because a raw database error can leak schema structure. Deliberate information
hiding, and easy to miss.

**User functions can raise structured errors.** `PgRaiseErrMessage` and
`PgRaiseErrDetails` mean a `RAISE` in PL/pgSQL with a JSON payload becomes a
well-formed API error. Combined with the GUC status mechanism from
[`../response/`](../response/), an application can define its own error contract
entirely in SQL.

**The body shape is a contract.** `code`, `message`, `details`, `hint` — clients
depend on all four fields and on which are null when.

---

## Traps

- **Reading `Error.hs` linearly.** 713 lines of rendering. Go constructor by
  constructor from `Error/Types.hs`, looking up each one's rendering.
- **Assuming the message text is incidental.** It is asserted byte-for-byte by
  the upstream io suite. It is a contract.
- **Assuming every error has a distinct code.** Some share; some carry the
  distinction in `details` instead. Catalogue rather than assume.
- **Missing the anonymous/authenticated split** in `PgError`.
- **Treating `RaiseError` as an edge case.** It is a documented extension point
  used by real applications.
- **Skipping `hint`.** It is where the remediation lives, and it is the most
  user-visible payoff of the whole module.

---

## Docs

[`../../docs/error/`](../../docs/error/)
