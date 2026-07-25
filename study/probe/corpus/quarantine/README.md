# Quarantine — oracle disagreements

Cases where the two oracles disagree: the `postgrest` binary built from
[`src/`](../../../../src/) does one thing, and an upstream assertion in
[`test/io/`](../../../../test/io/) or [`test/spec/`](../../../../test/spec/)
expects another.

**These are not failures of your understanding, and they do not count in any
score.** They are findings.

---

## What lands here

- The binary and an upstream assertion conflict on the same request.
- Reproduced at least twice, with fixtures and environment ruled out.

## What does not

- Your prediction being wrong. That is `DIVERGENT` and stays in its phase
  directory — it is the normal, valuable outcome.
- A case that fails because the io fixtures were not loaded. Check `io-init`
  first; the missing `Postgrest_Test_Authenticator` role alone produces dozens of
  convincing false findings.
- Anything you have not reproduced twice.

---

## Procedure

1. **Confirm it is real.** Re-run. Rule out fixtures, config drift, and
   environment. Most first-time quarantine candidates are environment.
2. **Minimize** to the smallest request that shows it, against the **binary
   alone**.
3. **Check the history.** `grep` [`CHANGELOG.md`](../../../../CHANGELOG.md) and
   `git log` the relevant module. A known, deliberate change is not a bug — but
   it may mean a stale test, which is still worth reporting.
4. **Open an upstream issue** with the minimal reproducer, the version, and what
   each oracle does. Follow
   [`CONTRIBUTING.md`](../../../../CONTRIBUTING.md).
5. **Record it here** — the case file, plus a link to the issue.
6. **Revisit at phase boundaries.** When it is resolved upstream, move the case
   back to its phase directory with the resolution noted.

**If the disagreement is security-relevant, do not open a public issue.** Use the
project's security disclosure process instead, and do not put a proof of concept
in this directory.

---

## Why this directory exists

Two things.

**It keeps the scoreboard honest.** An oracle disagreement counted as a failure
would send you to read the wrong code, looking for a mistake you did not make.

**It is where your first contribution comes from.** A minimized reproducer for a
genuine disagreement is a real, welcome upstream contribution — and it costs you
nothing beyond work you already did. See [`../../../PLAN.md`](../../../PLAN.md)
§7: contribution starts here, not in Phase 12.

---

## Cases

| Case | Found in phase | Binary does | Upstream expects | Issue | Status |
|---|---|---|---|---|---|
| *(none yet)* | | | | | |
