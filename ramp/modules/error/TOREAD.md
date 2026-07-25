# TOREAD — error (phase 7)

Shared phase with [`response`](../response/TOREAD.md); this module is built first, so
read this slice first.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing. Guess the number of error codes from what you know; the gap is calibration.

## Before reading `Error/Types.hs`

**Curriculum:** [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
— the PostgreSQL manual's **Error Codes** appendix. Read the class structure, not the
full list. Plus the `RAISE` statement in the PL/pgSQL chapter, for how a function
supplies message, detail, hint, and SQLSTATE.

**Curriculum:** [level 6](../../READING.md#level-6--http-as-a-contract) — RFC 9110 §15's
4xx entries, and `WWW-Authenticate`.

**Project docs, read critically:**

- [`docs/references/errors.rst`](../../../docs/references/errors.rst) — **upstream's own
  error reference.** Read it, then check it against `Error.hs` code by code. This is the
  highest-yield doc-bug hunt in the project: an error reference is exactly the kind of
  document that drifts, and every discrepancy is a small, welcome, easily-reviewed
  contribution ([`../../PLAN.md`](../../PLAN.md) §7).

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Error/Types.hs`](../../../src/PostgREST/Error/Types.hs) | 138 | the vocabulary and the four families. Read completely first |
| 2 | [`Error.hs`](../../../src/PostgREST/Error.hs) — **grep for codes first** | 713 | the exhaustive code list, mechanically, before reading prose |
| 3 | `Error.hs` — the status mapping | | error → HTTP status, as a table |
| 4 | `Error.hs` — the body construction | | message, details, hint; where each is `null` |
| 5 | `Error.hs` — the SQLSTATE mapping | | Postgres classes → statuses |
| 6 | [`App.hs:155`](../../../src/PostgREST/App.hs) and `:230` | 2 | `configClientErrorVerbosity`, and the anonymous-role flag on `PgError` |

Step 2 first is deliberate: reading `Error.hs` linearly and implementing what you notice
produces an incomplete ledger, and an incomplete ledger of error codes is precisely the
silent gap that doctrine forbids.

## Upstream tests, as specification

- [`test/spec/Feature/Query/ErrorSpec.hs`](../../../test/spec/Feature/Query/ErrorSpec.hs)
  — **the specification for error bodies.** Read every example; message text matters
- [`test/io/test_io.py`](../../../test/io/test_io.py) — the error assertions here run
  against your port unchanged
- [`test/spec/Feature/Query/EmbedDisambiguationSpec.hs`](../../../test/spec/Feature/Query/EmbedDisambiguationSpec.hs)
  — the 300 hint text, exactly
- [`test/spec/Feature/Auth/`](../../../test/spec/Feature/Auth/) — `PGRST3xx`; skim now,
  it is phase 8's material

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before the fuzzy suggestion

**Support:** the `fuzzyset` docs on Hackage — enough to know what algorithm upstream
uses. Then decide: port something comparable, or record a simplification. Python's
`difflib` and `rapidfuzz` are the options; neither will match exactly, and saying so is
the requirement.

## Alongside — needed at phase 8

[level 7](../../READING.md#level-7--tokens-and-verification) — RFC 7519 (JWT), complete,
including the security considerations. The `PGRST3xx` family you are cataloguing here is
phase 8's subject, so reading it now makes the ledger rows meaningful rather than
copied.

---

## Prerequisite scaffold docs

- [`docs/apirequest/explanation/parse-versus-resolve.md`](../../docs/apirequest/README.md)
  — the `PGRST1xx`/`PGRST2xx` split *is* that line, and you defined it.
- [`docs/plan/explanation/disambiguation.md`](../../docs/plan/README.md) —
  **required.** The 300 and its hint format are specified there.
- [`docs/maintx/reference/transaction-variables.md`](../../docs/maintx/README.md) —
  where `PgError` originates.
- [`docs/apirequest/reference/operators.md`](../../docs/apirequest/README.md) — invalid
  operator usage produces `PGRST1xx` codes.

---

## Docs you will write

Phase 7 is open until these and [`response`](../response/TOREAD.md)'s are all off
`planned` in [`../../docs/error/README.md`](../../docs/error/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `errors-carry-remediation.md` | explanation | Why `hint` is a design commitment. Include your guessed-versus-real code count and what the gap says about the project. `In PostgREST`. |
| `error-body-shape.md` | explanation | Why four fields, stable across every family; where `null` versus absent. |
| `pgrst-codes.md` | reference | **Scope ledger, all 42 codes** — family, status, message, port status. No silent gaps, and any simplification recorded. |
| `pg-error-mapping.md` | reference | The SQLSTATE → status table, citing `Error.hs`. |
| `raise-a-structured-error-from-sql.md` | how-to | `RAISE` so the server returns your code, message, details, hint. |
| `trigger-one-error-per-family.md` | tutorial | **Last.** One error per family, bodies read. Clean checkout. |

`pgrst-codes.md` is the most exhaustive ledger in the scaffold, and the one where a
missing row does the most damage — an absent error code reads as a supported one.
