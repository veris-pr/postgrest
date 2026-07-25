# PostgREST-py — Parity Completion Plan

**Goal:** 100% product parity with Haskell PostgREST, verified by the upstream
black-box io suite (modulo a documented skip-list of Haskell-only tests) plus
unit-level coverage of the hard pure-function modules. This plan complies with
the reviewer's valid findings (thin test coverage on the hard parts) and
finishes the port per `PORTING_PLAN.md` §6.

**Ground truth (this session, Docker-only):**

| Metric | Value |
|---|---|
| Python package | 6,969 LOC, 41 files |
| Haskell source | 12,054 LOC, 57 files |
| Unit tests | 334 LOC, 4 files (config, query-params, range, version) — **thin** |
| io black-box suite | 2,954 LOC, 123 tests |
| io pass rate | 98 / 137 fail / 2 error (41.9%) — corrected after io-fixture fix |
| Differential battery | 20/20 MATCH vs oracle (reads byte-exact) |
| Core read/mutate/embed/rpc failures | **3** (all auth/pool-entangled, not core logic) |
| Startup `/ready` (Docker) | 0.889s (< 1s io budget — suite runs) |
| **Key infra fix** | io suite needs its OWN fixtures (`test/io/fixtures/`) + the `Postgrest_Test_Authenticator` role (not created by any fixture — upstream Nix-harness role). Loaded via `io-init` service in `compose.dev.yaml`. Wrong fixtures caused ~30 spurious fails + 20 errors. |

**Failure clusters (grounded, stable across 2 runs):**

| Cluster | Fails | Root cause class |
|---|---|---|
| Logging/metrics | 31 | stderr log-line + metric format |
| Config CLI | 29 | `dump-config` format + validation + stdin + conn-string |
| Auth/JWT | 25 | secret-from-file, role_claim_key JSPath, aud, asymmetric |
| Pool/timeout | 13 | acquisition timeout, recovery, statement_timeout |
| Schemacache dump | 11 | `dump-schema` parity |
| Listener/reload | 9 | NOTIFY timing (unblocks role-settings) |
| Role-settings/isolation/hoisted | 6 | depends on listener reload |
| Admin lifecycle | 4 | graceful shutdown, ready/live |
| Version/URI | 4 | connection-string parsing |
| OpenAPI | 3 | spec edges |
| RPC | 1 | RPC edge |
| Other | 1 | — |
| Replica (infra) | 2 errors | PGREPLICAHOST not set (Haskell-only infra) |
| Core (embed/rpc/plain_get) | 0 | confirmed: all were fixture/pool-entangled, not core |

**Key finding on spec tests:** the 15,486 LOC Haskell `test/spec/` suite is
**HTTP black-box** (Wai in-process, real DB) — same surface as the io suite,
not pure unit tests. The real test-debt is **unit coverage of the pure
functions** (`read_plan_to_query`, `pg_fmt_*`, `action_plan`, `escape_ident`,
error rendering) — that's what Phase 1 targets.

---

## Architecture decisions

- **Two interleaved workstreams.** A = test debt (unit tests on hard pure
  modules); B = io fixes. After fixing a cluster, port its spec assertions as
  unit tests to lock the fix. This ships working parity sooner and each fix
  is regression-protected.
- **Docker-only.** All dev/test via `compose.dev.yaml` (`dev` service with
  mounted source + trust-auth db). No host-machine changes.
- **Hard-modules-first spec port.** Phase 1 prioritizes `query/`/`plan/`/
  `error/`/`sql_fragment` pure-function unit tests (≥90% coverage target per
  PORTING_PLAN §6). Query HTTP spec cases that duplicate io coverage are
  skipped to avoid redundant effort.
- **Finish line = 100% product parity.** io suite green minus a documented
  skip-list of genuinely Haskell-only tests (GHC runtime metrics, PG replica
  infra we don't run, prepared-statement internal accounting). Each skip is
  justified in `test/io/SKIP_LIST.md`.

---

## Task list

### Phase 0: Triage + scaffolding

- [ ] **T0.1** Confirm the 3 "core" failures are auth/pool-entangled (not
  core-read regressions) by running them with a valid anon role. Document.
- [ ] **T0.2** Spec-test scaffolding: `tests/unit/conftest.py` with fixtures
  that build `ApiRequest`/`SchemaCache`/`Table`/`Column` records inline (no
  DB) so pure-function unit tests can run anywhere.
- [ ] **T0.3** (Optional) Cold-start headroom: if any io timeouts are
  startup-margin-related, lazy-import `uvicorn`/`jwt` until serve-time to push
  `/ready` well under 1s. Only if T0.1 shows timing flakes.
- **Checkpoint:** core parity confirmed; unit-test harness can build inputs
  without a DB.

### Phase 1: Unit-test the hard pure modules (Workstream A)

- [ ] **T1.1** `sql_fragment` property tests: `escape_ident` round-trip +
  injection safety (fuzz identifiers → assert quoted + no breakout);
  `pg_fmt_filter`/`pg_fmt_logic_tree`/`pg_fmt_select_item`/`pg_fmt_order_term`
  → exact SQL string + params for each operator/quantifier.
- [ ] **T1.2** `read_builder` unit tests: `read_plan_to_query` for
  no-embed / to-one / to-many / M2M / spread / `!inner` → exact SQL +
  where-clause reuse for count.
- [ ] **T1.3** `plan` unit tests: `action_plan` resolution — unknown table,
  no-rel-between, ambiguous-rel, embed hint disambiguation, legacy-target-name
  warning. Build `SchemaCache` fixtures inline.
- [ ] **T1.4** `error` unit tests: every `PostgrestError` subclass → exact
  PGRST code + status + JSON shape + headers (byte parity with `Error.hs`).
- [ ] **T1.5** `mutate_builder` + `call_builder` unit tests: INSERT/UPDATE/
  DELETE/upsert SQL; RPC return-kind shaping (scalar/composite/void/setof).
- [ ] **T1.6** Coverage gate: `pytest --cov=postgrest_py/query
  --cov=postgrest_py/plan --cov=postgrest_py/error --cov=postgrest_py/schemacache`
  ≥90% on named modules.
- **Checkpoint:** unit suite green, coverage ≥90% on hard modules; spec-port
  harness reusable for later phases.

### Phase 2: Config CLI parity (Workstream B)

- [ ] **T2.1** `dump-config` byte-exact: match oracle's commented-defaults
  format, field ordering, Optional→commented (not `""`), missing
  `admin-server-*` fields. Verify: `diff <(postgrest --dump-config) <(oracle)`.
- [ ] **T2.2** Config validation errors (invalid values → correct PGRST code
  + message). Port relevant spec `OptionsSpec` assertions as unit tests.
- [ ] **T2.3** stdin config reading (`dburi` from stdin with/without EOL).
- [ ] **T2.4** Connection-string parsing (URI / key=val forms) for
  `--version`-with-uri tests.
- **Verify:** `pytest test/io -k "cli or config or dump"`.
- **Checkpoint:** config cluster green.

### Phase 3: Listener/reload (unblocks role-settings)

- [ ] **T3.1** NOTIFY `reload schema` / `reload config` / empty payload →
  debounced reload; serial ordering (config before schema).
- [ ] **T3.2** Listener connection lifecycle: exponential backoff, is-listener-on
  flag, `/ready` reflects it.
- [ ] **T3.3** Role-settings + isolation-level + hoisted function settings
  (work_mem) — now unblocked by reload. Apply in `main_tx` GUC order.
- **Verify:** `pytest -k "reload or role_settings or isolation or work_mem or hoisted or notify"`.
- **Checkpoint:** listener + role-settings green.

### Phase 4: Auth/JWT

- [ ] **T4.1** Secret-from-file (read JWT secret from a file path).
- [ ] **T4.2** `role_claim_key` JSPath (full JSPath evaluation, not just
  `.role`).
- [ ] **T4.3** `aud` claim validation.
- [ ] **T4.4** Binary JWT secret (base64) + asymmetric (RS/ES via JWK set)
  edge cases.
- [ ] **T4.5** JWT cache invalidation on secret reload.
- **Verify:** `pytest test/io/test_auth.py`.
- **Checkpoint:** auth cluster green.

### Phase 5: Logging/metrics/observability

- [ ] **T5.1** Apache access-log line format byte-exact (log-level tiers:
  crit/error/warn/info/debug gating).
- [ ] **T5.2** stderr error logging (schema-cache load error, pool req
  observation, listener connection errors).
- [ ] **T5.3** Prometheus metrics format (`/metrics`) — pool, schema cache,
  tx counts; no GHC-specific metrics (documented skip).
- **Verify:** `pytest -k "log or metric or observ or stderr"`.
- **Checkpoint:** logging green.

### Phase 6: Admin lifecycle + pool/recovery

- [ ] **T6.1** Graceful shutdown waits for in-flight requests; admin
  ready/live dependent on main app.
- [ ] **T6.2** Pool acquisition timeout + automatic recovery + retry-after.
- [ ] **T6.3** Statement-timeout tests (change/hold connection).
- **Verify:** `pytest -k "admin or pool or timeout or recovery or graceful"`.
- **Checkpoint:** admin/pool green.

### Phase 7: Schemacache dump + OpenAPI edges

- [ ] **T7.1** `dump-schema` JSON parity (structure + keys + ordering).
- [ ] **T7.2** OpenAPI spec edges (ignore-privileges, security, proxy-uri,
  disabled mode, root spec).
- **Verify:** `pytest -k "schema_cache or dump_schema or openapi"`.
- **Checkpoint:** schemacache/openapi green.

### Phase 8: Core stragglers + legacy target names

- [ ] **T8.1** Resolve the 3 auth/pool-entangled "core" fails from Phase 0
  (now that auth/pool are fixed).
- [ ] **T8.2** Legacy target names (#26): deprecation warning + filter/order
  resolution by relation name vs alias.
- **Verify:** differential battery 20/20 + targeted io.
- **Checkpoint:** core + legacy green.

### Phase 9: Coverage gate + full io green

- [ ] **T9.1** Coverage ≥90% on `query/`/`plan/`/`error/`/`sql_fragment`.
- [ ] **T9.2** Full io suite green; write `test/io/SKIP_LIST.md` documenting
  each skipped test + justification (Haskell-only).
- [ ] **T9.3** Differential battery expanded (mutations/RPC/embeds with
  `tx=rollback` to avoid DB pollution) — full parity check vs oracle.
- **Checkpoint:** parity complete.

---

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Some io failures are timing-flaky (0.889s vs 1s budget) | Med | T0.3 lazy-import headroom; re-run 2× to flag flakes |
| Spec tests are HTTP not pure → "porting" them duplicates io | Med | Phase 1 writes *pure-function* unit tests, not HTTP ports; skip redundant Query HTTP cases |
| Replica tests need PG replication infra | Low | Documented skip (Haskell-only infra) unless product needs it |
| GHC runtime metrics have no Python equivalent | Low | Documented skip in SKIP_LIST.md |
| `dump-config` byte parity fragile across versions | Med | Pin to oracle output snapshot; diff in CI |

## Open questions

- None blocking. Decisions (parity bar, spec scope, interleaved) are locked.