# TODO — response

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] Predict status and headers for the 20 edge cases in `HOWTO.md §1`.
      *Accept:* committed before reading. **Not delegable.**
- [ ] Score at the end of the phase. *Accept:* ≥90%, or a written note on what
      the misses have in common.

## Read

- [ ] Read [`Response.hs`](../../../src/PostgREST/Response.hs). *Accept:* every
      source of a response status code listed and cited.
- [ ] Read [`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs) in both
      directions. *Accept:* you can compute `Content-Range` by hand for a given
      result set and count preference.
- [ ] Resolve the Phase 3 open question: `limit`/`offset` versus the `Range`
      header. *Accept:* the interaction stated and cited.
- [ ] Read [`MediaType.hs`](../../../src/PostgREST/MediaType.hs). *Accept:* every
      media type PostgREST knows, and which assert cardinality.
- [ ] Read [`GucHeader.hs`](../../../src/PostgREST/Response/GucHeader.hs).
      *Accept:* the decode path from GUC to header.
- [ ] Read [`Performance.hs`](../../../src/PostgREST/Response/Performance.hs).
      *Accept:* how `Server-Timing` and plan output are produced.
- [ ] Read [`OpenAPI.hs`](../../../src/PostgREST/Response/OpenAPI.hs) **last**.
      *Accept:* which spec parts come from tables, routines, and config.

## Probe

- [ ] Negotiation corpus: `*/*`, weighted `q` values, unknown type, absent
      `Accept`. *Accept:* predictions first; cases in `probe/corpus/phase-7/`.
- [ ] Range corpus: satisfiable, unsatisfiable, open-ended, with and without a
      count preference. *Accept:* `Content-Range` predicted each time.
- [ ] `vnd.pgrst.object+json` with zero, one, and many rows. *Accept:* connected
      to `failNotSingular` from Phase 6.
- [ ] CSV output with nulls, quoting, and an embedded resource. *Accept:* the
      edge cases documented.
- [ ] `HEAD` versus `GET`. *Accept:* you can say whether the body is computed.
- [ ] `Location` on `POST` — with and without a known primary key, with each
      `Prefer: return=` value. *Accept:* the conditions for its presence stated.

## Experiment

- [ ] Write a database function that sets a response header via `set_config` on
      `response.headers`. *Accept:* the header observed on a real response.
- [ ] Do the same for the status code. *Accept:* observed, and the mechanism
      explained.
- [ ] Write down what it means that any function can set any header.
      *Accept:* included in the explanation doc.

## Catalogue

- [ ] `[delegable]` `docs/response/reference/status-codes.md` — scope ledger:
      every status, when produced, from where, cited.
- [ ] `[delegable]` `docs/response/reference/media-types.md` — scope ledger:
      every media type, its meaning, whether it asserts cardinality.
- [ ] `[delegable]` `docs/response/reference/response-headers.md` — scope ledger:
      every header PostgREST may set and what determines it.

## Document

- [ ] `docs/response/explanation/content-negotiation.md` — the rules including
      the custom `vnd.pgrst.*` types. **Not delegable.**
- [ ] `docs/response/explanation/database-set-headers.md` — the GUC mechanism,
      your working example, and its security implications. **Not delegable.**
- [ ] `docs/response/explanation/what-openapi-cannot-say.md` — the limits of the
      generated spec, traced back to Phase 2's inference.
- [ ] `docs/response/how-to/compute-content-range-by-hand.md`.

## Ledger

- [ ] What does `Response.hs` do that your docs do not cover?

## Open questions

- [ ] Is the body computed and discarded for `HEAD`, or skipped?
- [ ] Can a GUC-set header override a header PostgREST sets itself?
- [ ] What happens when two functions in one request both set `response.status`?
- [ ] Does the OpenAPI document reflect the *requesting role's* privileges, or
      the schema cache as loaded?
