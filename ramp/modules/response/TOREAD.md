# TOREAD — response (phase 7)

Shared phase with [`error`](../error/TOREAD.md). Read that module's slice **first** —
its types are referenced throughout the success path.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing new. The twenty predictions come from what you already believe about HTTP; that
is the measurement.

## Before reading `Response.hs`

**Curriculum:** [level 6](../../READING.md#level-6--http-as-a-contract)

| Read | For |
|---|---|
| RFC 9110 §15 — status codes | reference; the 2xx and 4xx entries this server uses |
| RFC 9110 — `Range`, `Content-Range`, 206, 416 | **the hard part of this phase.** Read properly, do not reason it out |
| RFC 9110 — `Vary`, `Content-Location` | both are set here |
| RFC 9111 — caching | background for phase 10's `Cache/Sieve.hs`; skim |

**Project docs, read critically:**

- [`docs/references/api/`](../../../docs/references/api/) — the whole directory is this
  module's contract as documented. Read it against the source; this is the richest
  source of doc bugs in the project, because the API surface is what users read most.
- [`docs/references/api/openapi.rst`](../../../docs/references/api/) if present, for
  the OpenAPI feature's intent.

## Reading the source

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs) | small | SQL-set headers and status. Read first — small and surprising |
| 2 | [`Performance.hs`](../../../src/PostgREST/Response/Performance.hs) | small | `Server-Timing` shape |
| 3 | [`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs) | 121 | **re-read from phase 3**, now for the `Content-Range` computation rather than the parse |
| 4 | [`Response.hs`](../../../src/PostgREST/Response.hs) | 302 | the bulk. Turn its conditionals into a decision table as you read |
| 5 | [`App.hs:250–270`](../../../src/PostgREST/App.hs) | 20 | `toWaiResponse` — **header append order**, `Server-Timing`, `Vary`, `Warning` |
| 6 | [`OpenAPI.hs`](../../../src/PostgREST/Response/OpenAPI.hs) | 454 | last, and skippable within the phase if recorded as deferred |

Step 4's decision table is worth building explicitly — it becomes
`reference/status-codes.md`, and a table is much easier to compare against the binary
than prose is.

## Upstream tests, as specification

- [`test/spec/Feature/Query/SingularSpec.hs`](../../../test/spec/Feature/Query/SingularSpec.hs)
  — singular responses, the clearest statement of the 0/1/2-row behaviour
- [`test/spec/Feature/Query/RangeSpec.hs`](../../../test/spec/Feature/Query/RangeSpec.hs)
  — **the specification for `Content-Range`.** Read every example
- [`test/spec/Feature/HttpHeaderSpec.hs`](../../../test/spec/Feature/HttpHeaderSpec.hs)
  — header behaviour
- [`test/spec/Feature/Query/Preferences/`](../../../test/spec/Feature/Query/Preferences/)
  — `Preference-Applied`
- [`test/spec/Feature/Query/ServerTimingSpec.hs`](../../../test/spec/Feature/Query/ServerTimingSpec.hs)
- [`test/spec/Feature/OpenApi/`](../../../test/spec/Feature/OpenApi/) — six files;
  the OpenAPI contract
- [`test/spec/Feature/OptionsSpec.hs`](../../../test/spec/Feature/OptionsSpec.hs) —
  the `NoDb` path
- [`test/spec/Feature/Query/NullsStripSpec.hs`](../../../test/spec/Feature/Query/NullsStripSpec.hs)
  — body shaping
- [`test/spec/Feature/Query/RawOutputTypesSpec.hs`](../../../test/spec/Feature/Query/RawOutputTypesSpec.hs)
  — non-JSON output

Behavioural intent only; log ports in
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md).

## Before `openapi.py`

**Support:** the OpenAPI (Swagger) 2.0 specification, for the document shape upstream
emits — it uses `swagger2`, so the output is 2.0 rather than 3.x.
**Upstream source:** [`Config/Proxy.hs`](../../../src/PostgREST/Config/Proxy.hs) — the
proxy URI feeds the document's host and basePath, even though the config module itself
is phase 9.

## Alongside — needed at phase 8

[level 7](../../READING.md#level-7--tokens-and-verification) — RFC 7519 (JWT). Short,
and phase 8 is a small module where the reading is most of the work. Read it during
this phase.

---

## Prerequisite scaffold docs

- [`docs/apirequest/reference/prefer-header.md`](../../docs/apirequest/README.md) —
  **required.** Half of this module's behaviour is `Prefer`-driven, and the ledger is
  your checklist.
- [`docs/maintx/reference/transaction-variables.md`](../../docs/maintx/README.md) —
  `response.headers` and `response.status` are GUCs you already catalogued.
- [`docs/schemacache/reference/cache-contents.md`](../../docs/schemacache/README.md) —
  column order, for CSV and OpenAPI properties.
- [`docs/probe/reference/verdicts.md`](../../docs/probe/README.md) — re-read; header
  comparison makes normalization decisions matter more here than anywhere else.

---

## Docs you will write

Phase 7 is open until these and [`error`](../error/TOREAD.md)'s are all off `planned`
in [`../../docs/response/README.md`](../../docs/response/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `the-contract-surface.md` | explanation | Why status and headers are the API. Why `Content-Range` is harder than it looks. `In PostgREST`. |
| `sql-can-set-headers.md` | explanation | Response GUCs, and why the inverted direction of control exists. |
| `status-codes.md` | reference | **Scope ledger:** every status, its condition, port status. Built from the §4 decision table. |
| `response-headers.md` | reference | **Scope ledger:** every header, source, port status, plus the ordering rule. |
| `openapi-output.md` | reference | The document's shape section by section — and any deferral, recorded explicitly. |
| `predict-status-and-headers.md` | how-to | The procedure, **and your twenty-case score including the misses**. |
| `make-sql-set-a-header.md` | tutorial | **Last.** Clean checkout. |
