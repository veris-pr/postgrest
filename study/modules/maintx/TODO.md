# TODO — maintx

Order mirrors [`HOWTO.md`](HOWTO.md).

## Predict

- [ ] List every statement PostgreSQL receives for one authenticated
      `GET /projects?id=eq.1`, in order. *Accept:* committed before reading.
      **Not delegable.**
- [ ] Predict the isolation-level precedence across global config, role settings,
      and function settings. *Accept:* written before reading `planIsoLvl`.

## Read

- [ ] Read [`MainTx.hs`](../../../src/PostgREST/MainTx.hs) end to end.
      *Accept:* you can list the per-request GUCs in order, unaided.
- [ ] Read `planTxMode` (`:106`) and `planIsoLvl` (`:110`). *Accept:* precedence
      rules stated and cited.
- [ ] Read `actionResult` (`:117`) and the decoders `planRow` (`:249`) /
      `standardRow` (`:261`). *Accept:* you can say what the decoded result
      carries, and what `Content-Range` will be able to say in Phase 7.
- [ ] Read the failure checks (`:215`, `:224`, `:230`). *Accept:* each explained
      with the `Prefer` value that triggers it.
- [ ] Read `optionalRollback` (`:237`). *Accept:* you can explain the response
      describing a rolled-back write.

## Experiment

- [ ] Create your own table and a policy reading
      `current_setting('request.jwt.claims', true)`. *Accept:* allow and deny
      both demonstrated. **Do not use the io fixture's main tables.**
- [ ] Break the policy deliberately — unexpected claim name, role without the
      policy. *Accept:* predicted first, outcome explained.
- [ ] Compare `current_setting(…, true)` with the strict form. *Accept:* both
      failure modes observed and explained.
- [ ] Set isolation at two levels simultaneously; verify precedence.
      *Accept:* matches your prediction, or the miss is explained.
- [ ] Probe each failure condition: `PUT` not matching its filter;
      `vnd.pgrst.object+json` with zero and with many rows; `DELETE` with
      `Prefer: max-affected=1` matching several. *Accept:* three cases in
      `probe/corpus/phase-6/`.
- [ ] Call a `VOLATILE` function via `GET`, then via `POST`. *Accept:* the
      difference explained via `planTxMode`.
- [ ] Mutate with `Prefer: tx=rollback`; confirm nothing persisted.
      *Accept:* verified in `psql`, not only in the response.
- [ ] Compare a database error's rendering when authenticated and when anonymous.
      *Accept:* the difference observed and connected to the `Authenticated` flag
      in `PgError`.

## Document

- [ ] `docs/maintx/explanation/one-transaction-per-request.md` — **sequence
      diagram mandatory**. **Not delegable.**
- [ ] `docs/maintx/explanation/how-rls-sees-the-jwt.md` — the full bridge from
      `Authorization:` header to a value inside a policy, with your working
      example. **Not delegable.**
- [ ] `docs/maintx/reference/request-gucs.md` — scope ledger: every GUC set, in
      order, with what reads it.
- [ ] `docs/maintx/how-to/write-a-policy-that-reads-jwt-claims.md` — the
      procedure, from your step-3 experiment.

## Ledger

- [ ] What does `MainTx.hs` do that your docs do not cover? *Accept:* each item a
      later TODO or an out-of-scope line with a reason.

## Open questions

- [ ] What happens if the pre-request hook raises an exception — is the
      transaction aborted before the main statement runs?
- [ ] Are the failure checks able to see how many rows *would* have been
      affected without doing the work? If not, why not?
- [ ] How do role settings from `pg_db_role_setting` interact with GUCs set by
      the request — which wins, and is that ordering deliberate?
- [ ] Does a read-only transaction change what a `STABLE` function may do?
