# TODO — probe

Phase 0. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the
same commit.

**Not delegable** — see [`../KICKSTART.md`](../KICKSTART.md#the-delegation-boundary).
The single exception: adding a new pure function to `normalize.py` *together with
its test*, once the module's shape exists. Never verdict logic.

---

## Gate

- [ ] `nix-shell --run postgrest-test-io` passes on a clean checkout
      — *accept:* full suite green; note the wall-clock time in your notes
- [ ] `nix-shell --run postgrest-test-spec` passes
      — *accept:* full suite green
- [ ] `which postgrest` inside the nix shell resolves to a built binary
      — *accept:* the path is printed and the binary runs `postgrest --version`

## Adapter

- [ ] Read [`test/io/postgrest.py`](../../test/io/postgrest.py) end to end and write
      a paragraph in `docs/probe/explanation/predict-then-check.md` on what it
      solves that a naive launcher does not
      — *accept:* names at least readiness-waiting, unix sockets, and cleanup of an
      already-dead process
- [ ] `Subject` protocol: `name`, `start()`, `request()`, `stop()`
      — *accept:* mypy --strict clean; both implementations below satisfy it
      structurally
- [ ] `BinarySubject` — launches the real binary, waits for readiness via the admin
      endpoint (not `sleep`), logs the absolute path it launched
      — *accept:* starts and stops cleanly 20 times in a loop with no orphans
- [ ] `PyrestSubject` — same interface over the port's console script
      — *accept:* starts, returns 501, stops cleanly
- [ ] Decide and document the database-isolation strategy (separate DBs vs
      sequential against a reset fixture)
      — *accept:* the decision and its reason are a comment in `adapter.py`

## Normalization

- [ ] `drop_date` + test
- [ ] `drop_server_timing_values` (keep which metrics are present) + test
- [ ] `normalize_server_header` (version substring) + test
- [ ] `parse_json_body` — compare structures, preserve array order + test
      — *accept:* a test proves reordering an array is still `DIVERGENT`
- [ ] `collapse_whitespace` for error `details` and `hint` + test
- [ ] `normalize_pg_log` — strip timestamp, pid, connection id; **keep SQL text
      byte-exact** + test
- [ ] `derive_content_length` from the normalized body + test
      — *accept:* a test proves a body-only difference is not masked
- [ ] `normalize_all` composing them in a fixed, documented order + test
      — *accept:* order is documented and a test pins it

## Verdicts

- [ ] `Verdict` enum: `PASS`, `DIVERGENT`, `NOT_IMPLEMENTED`,
      `ORACLE_DISAGREEMENT`, `ERROR`
- [ ] `compare(subjects, expected)` → verdict + a human-readable diff
      — *accept:* the diff names the first differing field, not a wall of bytes
- [ ] `NotImplementedError` from the port maps to `NOT_IMPLEMENTED`, never to
      `ERROR` and never to a skip
      — *accept:* a test asserts this specifically
- [ ] harness-internal exceptions map to `ERROR`, distinctly from `DIVERGENT`
      — *accept:* a test kills a subject mid-request and asserts `ERROR`

## Corpus

- [ ] `Case` dataclass + YAML loader, validating on load
      — *accept:* a malformed case raises with the file path and the bad field
- [ ] loader refuses a case whose `phase` disagrees with its directory
      — *accept:* test covers the mismatch
- [ ] `expected:` is writable only by `probe record`; `predicted:` never
      overwritten
      — *accept:* a test proves `record` preserves an existing `predicted:`

## Trace

- [ ] Enable and read PG statement logs (`log_statement`, `log_line_prefix`)
      — *accept:* a known statement is found in the log from a test
- [ ] Attribute statements to a request; document *why* one connection per request
      makes attribution unambiguous
      — *accept:* the reason is a comment, so nobody later pools it away
- [ ] Poll with timeout for expected statements rather than reading once
      — *accept:* a test passes 20 consecutive runs with no flake

## Runner

- [ ] `probe run <case-or-dir>` — one line per case, verdict first
- [ ] `probe run --all`
- [ ] `probe trace <case>` — response beside SQL, plus the binary path used
- [ ] `probe record <case>`
- [ ] `probe quarantine` — lists disagreements with both observed behaviours
- [ ] non-zero exit on any `DIVERGENT` or `ERROR`; zero on `NOT-IMPLEMENTED`
      — *accept:* documented in `docs/probe/reference/verdicts.md`, tested

## Self-test corpus — **the phase gate**

- [ ] `phase-0/wrong-on-purpose.yaml` → `DIVERGENT`
- [ ] `phase-0/unimplemented.yaml` → `NOT-IMPLEMENTED`
- [ ] `phase-0/date-header-only.yaml` → `PASS`
- [ ] `phase-0/port-not-running.yaml` → `ERROR`
- [ ] all four assert their expected verdict in `tests/probe/`
      — *accept:* `pytest tests/probe -q` green, and these four are the reason
        phase 0 can be called done

## Docs — phase 0 is not done without these

- [ ] `docs/probe/explanation/predict-then-check.md` — why prediction precedes
      reading, ending with its `In PostgREST` section
- [ ] `docs/probe/reference/verdicts.md` — scope ledger of all five verdicts and
      exit codes
- [ ] `docs/probe/how-to/add-a-case.md`
- [ ] `corpus/MANIFEST.md` started, even though empty

## Ledger

- [ ] `corpus/MANIFEST.md` records: nothing ported from `test/spec/` yet, and the
      rule that only behavioural intent may be
