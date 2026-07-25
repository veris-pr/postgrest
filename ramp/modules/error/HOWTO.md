# HOWTO — error

Phase 7, and **built before** [`response`](../response/HOWTO.md) — its types are
referenced throughout the success path.

Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading: [`TOREAD.md`](TOREAD.md) ·
Checklist: [`TODO.md`](TODO.md)

Partly delegable: `types.py` is mechanical. The SQLSTATE mapping and message text are
not — they are parity surface.

---

## 0. Predict

1. How many distinct error codes do you think PostgREST has? Write a number.
2. For `GET /nonexistent_table` — status, code, and roughly what message?
3. For a unique-constraint violation on `POST` — status and code?
4. Should the error body differ for an authenticated versus an anonymous user? Why?

Answer 1 is a good calibration exercise: the real number is in
[`README.md`](README.md), and most people guess low by a factor of several. That gap
*is* the phase's point — this project treats failure as a first-class surface.

## 1. Read `Error/Types.hs`, then enumerate every code

138 lines of vocabulary. Then grep `Error.hs` for every `PGRST` code and build the
complete list. **Do this mechanically, not by reading prose** — the ledger must be
exhaustive, and a code you missed is a silent gap.

```bash
grep -o 'PGRST[0-9][0-9][0-9]' ../../src/PostgREST/Error.hs | sort -u
```

*Verify:* your count matches, and every code has a row in `reference/pgrst-codes.md`
before you write any implementation.

## 2. `types.py` — mirror the hierarchy

Mirror upstream class for class. Delegable.

*Gotcha:* resist collapsing the families into one exception with a code field. The
hierarchy is what lets a divergence be reported as a class mismatch rather than a
string diff, and it is what makes `except SchemaCacheError` meaningful in the pipeline.

*Verify:* `mypy --strict` clean; every family is a distinct subclass.

## 3. The SQLSTATE → status mapping

A table. Build it as a table in code and in the ledger simultaneously.

*Verify:* one test per Postgres error class you can trigger — unique violation, foreign
key violation, insufficient privilege, undefined table, check violation.

*Gotcha:* insufficient privilege maps to 401 or 403 depending on whether a JWT was
supplied. That distinction is upstream's and it is easy to flatten.

## 4. `__init__.py` — error to response

Status, code, the four-field body, and headers where applicable.

*Gotcha:* `details` and `hint` are sometimes `null` rather than absent or empty. Match
which.

*Gotcha:* message text is parity surface. Upstream's io tests assert on messages, so
"close enough" fails.

## 5. Trigger one error per family, for real

Not unit tests — actual requests against both servers. `PGRST0xx` needs the cache
absent or the connection down; `PGRST3xx` needs a bad token (stubbed until phase 8, so
some of these are deferred).

*Verify:* `probe run corpus/phase-7/` for the codes reachable now; the JWT family is
recorded as `planned (phase 8)` in the ledger rather than omitted.

## 6. The fuzzy suggestion

Upstream uses `fuzzyset` for "did you mean" table names. Either port a comparable
algorithm or record the difference as a simplification.

*Gotcha:* do not claim parity you do not have. A differing suggestion string is a
recorded simplification; an unrecorded one is a lie in the ledger.

## 7. Documentation

- `explanation/errors-carry-remediation.md`
- `explanation/error-body-shape.md`
- `reference/pgrst-codes.md` — the ledger, all 42
- `reference/pg-error-mapping.md`
- `how-to/raise-a-structured-error-from-sql.md`
- `tutorials/trigger-one-error-per-family.md`

---

## Done when

[`TODO.md`](TODO.md) complete, and, jointly with
[`response`](../response/HOWTO.md), [`../../PLAN.md`](../../PLAN.md) phase 7:

- **every one of the 42 codes has a ledger row with a status**
- the SQLSTATE mapping is complete and tested for every class you can trigger
- message text matches for every implemented code
- error class hierarchy mirrors upstream's, and divergences report class mismatches

## Gotchas worth a day each

**Enumerate the codes mechanically before implementing.** Reading `Error.hs` and
implementing what you notice guarantees an incomplete ledger, and an incomplete ledger
of error codes is exactly the silent gap doctrine forbids.

**Message text is not decoration.** Upstream's io suite asserts on it, users match on
it, and it is the difference between a passing and a failing acceptance run.

**Phase 3 debts come due here.** If your parser's error representation lacks position
information, `PGRST1xx` messages cannot match, and the fix is in phase 3's parser rather
than here.

**Do not fake the fuzzy suggestion.** Record the simplification. This is the smallest,
most tempting place in the project to overstate parity, which makes it the best place to
practise not doing that.
