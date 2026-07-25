# error

**Ports:** [`Error.hs`](../../../src/PostgREST/Error.hs) (713) ·
[`Error/Types.hs`](../../../src/PostgREST/Error/Types.hs) (138)
**Phase:** 7 (shared with [`response`](../response/README.md), and built **first**) ·
**Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/error/README.md`](../../docs/error/README.md)

---

## What this module is

Every way a request can fail, turned into an HTTP response. 851 lines across two files
— larger than `Response.hs`, `MainTx.hs`, and `Query.hs` individually, which tells you
how seriously this project takes failure.

**42 PGRST codes**, in four families:

| Family | Meaning | Origin |
|---|---|---|
| `PGRST0xx` | connection and schema-cache problems | the server's own state |
| `PGRST1xx` | request problems — parse, structure, unsupported | stage 2 and 3 |
| `PGRST2xx` | schema-cache problems — unknown table, ambiguous embed | stage 3 |
| `PGRST3xx` | JWT problems | stage 1 |

The families map onto the pipeline's rejection points, which is not a coincidence — the
code tells you *where* the request died, and that is deliberate design.

## The body shape is stable

Every error, from every family, returns the same four fields:

```json
{"code": "PGRST116", "message": "…", "details": "…", "hint": "…"}
```

`message` says what happened; `details` says what specifically; **`hint` says what to
do about it.** The `hint` field is a design commitment, not a nicety — PostgREST
errors are expected to be actionable, and the ambiguous-embed error listing candidate
relationships is the clearest example.

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`types.py`](../../pyrest/error/types.py) | `Error/Types.hs` | The error vocabulary. **First thing built in phase 7** — mechanical and delegable |
| [`__init__.py`](../../pyrest/error/__init__.py) | `Error.hs` | Error → response: status, code, body, headers |

## Key concepts to carry over

**Mirror the hierarchy, compare on class.** `pyrest/error/types.py` mirrors upstream's
error types class for class, so a divergence reports *"expected `ApiRequestError`
subclass, got `SchemaCacheError`"* rather than a string diff. Compare on class first,
then PGRST code, then message text — message text is the least significant and the most
likely to churn upstream.

**`PgError` carries an authenticated flag.** [`App.hs:230`](../../../src/PostgREST/App.hs)
computes `Just authRole /= configDbAnonRole` and passes it in, because the detail
exposed differs for authenticated versus anonymous requests. That is
information-disclosure control, not formatting.

**Client error verbosity is configurable.** `configClientErrorVerbosity` is read at
[`App.hs:155`](../../../src/PostgREST/App.hs), so the same error can render differently
by config. Port the switch even though phase 9 owns the config.

**SQLSTATE maps to HTTP status.** Postgres error classes become statuses — insufficient
privilege becomes 403 or 401 depending on the role, unique violation becomes 409,
undefined table becomes 404. The mapping is a table and it belongs in the ledger.

**Some errors carry headers.** 300 responses carry the candidate hint; some carry
`WWW-Authenticate`.

## Parity traps

- **Message text is parity surface.** Not just the code. Users match on messages and
  upstream's io tests assert them.
- **`details` and `hint` are sometimes `null`**, not empty strings, and the distinction
  is visible in JSON.
- **The 300 hint lists candidates in a specific order** — derived from the schema cache,
  so ordering originates in phase 2.
- **401 versus 403** depends on whether a JWT was supplied at all, not merely on
  permission.
- **`PGRST002` when the cache is empty** must not be confused with an unknown-table
  error. Different family, different meaning.
- **Fuzzy matching for "did you mean"** — upstream uses `fuzzyset` to suggest table
  names. If you do not port the same algorithm, the suggestion text will differ; record
  that as a simplification rather than pretending it matches.
- **Parse errors carry Parsec position information** from phase 3. If your parser's
  error representation was decided casually, it shows up here as an unfixable diff.

## Deliberately deferred

| Thing | To |
|---|---|
| `configClientErrorVerbosity` actually being configurable | phase 9 |
| Error observations and logging | phase 11 |
| Errors from the listener and admin server | phase 10 |
