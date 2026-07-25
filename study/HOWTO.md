# HOWTO — the outer loop

How to run a phase, resume after a break, and handle the two things that will
eat your week: a surprise you can't explain, and an oracle disagreement you
shouldn't be chasing.

Module HOWTOs (`modules/<module>/HOWTO.md`) describe the work inside a module.
This is the loop *around* them.

---

## 1. Running a phase

In order. Step 2 exists because step 4 is where the value is, and step 4 only
works if step 2 happened first.

1. **Open the gate.** Read `PREREQUISITES.md` for the module the phase covers
   ([`PLAN.md §5`](PLAN.md) names it). Tick honestly. A red box is a pointer into
   [`READING.md`](READING.md) — read that slice now, not after you're confused.
2. **Predict, before reading anything.** Write predictions into
   `probe/corpus/phase-N/`: for these requests, this status, these headers, this
   body, this SQL. **Commit them.** The commit is the timestamp that keeps you
   honest. If you cannot form a prediction at all, write `NOT-PREDICTED` with a
   note on what you'd need to know — that is also information.
3. **Pull the reading slice.** `TOREAD.md`'s "Before *stage*" list. That, and
   only that. Reading three chapters ahead is a way of avoiding the work.
4. **Probe.** Run the predictions. Read the verdict table. The `DIVERGENT` rows
   are your reading list for step 5 — you now have *specific questions*, which
   is the only way to read 1,200 lines of Haskell without drowning.
5. **Read the source.** The files named in the module `README.md`. Keep a scratch
   list of questions you cannot answer; drop them into the module `TODO.md`.
   Many answer themselves two files later.
6. **Write the docs.** The Diátaxis deliverables the phase names. Diagram
   mandatory where the phase says so. Every explanation doc ends with an
   **"In PostgREST"** section: exact source links, what the module does, what it
   special-cases, and what surprised you.
7. **Re-predict.** New cases, adjacent to the ones you got wrong. If you still
   cannot predict them, step 6's document is fiction and the phase is not done.
8. **Ledger.** What does the module do that your docs don't cover? Each answer
   becomes a TODO item or an explicit out-of-scope line with a reason.
9. **Check the exit criteria.** All green, or the phase is open.

---

## 2. Resuming cold

You will come back after two weeks with no memory of where you were.

1. `git log --oneline -20` — the commits are the work log, and the prediction
   commits show what you were about to test.
2. The first unchecked box in the current module's `TODO.md`.
3. `docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe run --phase N`
   — the verdict table is the true state, more reliable than memory.
4. If none of that orients you, the last explanation doc you wrote is the best
   summary of what you understood. That is much of why you write them.

**Leave a breadcrumb before you stop.** An unchecked TODO with one line under it
(`<!-- stopped: can't explain why Plan.hs:412 re-resolves the alias -->`) costs
ten seconds and saves an hour.

---

## 3. The probe commands

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace 'GET /projects?select=id,clients(name)'
```

Response and emitted SQL, side by side. The workhorse — use it constantly.

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe run --phase N
```

Every prediction in the phase corpus, with verdicts.

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe record --case <name>
```

Capture actual behaviour into a case file — **only** after you have written and
run your own prediction. Recording first turns the exercise into transcription.

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe diff --case <name>
```

Prediction against reality, field by field, for one case.

---

## 4. The surprise protocol

`probe` says `DIVERGENT`. **This is a good day** — it is the only reliable signal
that you believed something false. Work it properly:

1. **Suspect the harness first.** Is the difference in a field
   `probe/normalize.py` should have normalized — a timestamp, a connection id, a
   plan cost, a `Server` header? Normalization bugs look exactly like real
   divergences. Check this every time; it costs seconds.
2. **Write down what you expected and why.** Before investigating. The *reason*
   for the wrong belief is the thing worth knowing — a mistaken mental model will
   generate more wrong predictions until you find it and name it.
3. **Minimize.** Cut the request down until removing one more thing makes the
   surprise disappear. The minimal case usually names the mechanism by itself.
4. **Read the Haskell with the specific question.** Not "how does embedding
   work" but "why does *this* column get a `::text` cast here".
5. **Record the corrected understanding** in the module's explanation doc, in the
   "what surprised me" section. Do not just fix the prediction file — the
   prediction was a symptom.
6. **Keep the case.** It stays in the corpus and costs nothing.

If step 4 doesn't resolve it, in order: `grep` the
[`CHANGELOG.md`](../CHANGELOG.md); find the upstream PR that introduced the
behaviour and read the review thread; check whether
[`test/spec/`](../test/spec/) asserts it — the assertion often states intent more
clearly than the implementation.

**A surprise you routed around is a debt.** It will resurface two phases later
wearing a different disguise.

---

## 5. Oracle disagreements

Two oracles: the Haskell binary and the upstream suites' assertions. When they
conflict, `probe` reports `ORACLE-DISAGREEMENT` and quarantines the case.

**This is not a gap in your understanding.** Do:

1. Confirm it is real — re-run; rule out fixtures and environment (the io suite
   needs its own fixtures plus the `Postgrest_Test_Authenticator` role, see
   [`compose.dev.yaml`](../compose.dev.yaml)).
2. Minimize to a reproducer against the **binary alone**.
3. Open an upstream issue with that reproducer.
4. Record it in `probe/corpus/quarantine/` with a link to the issue.

These cost nothing beyond work you already did, and they are real contributions.
See [`PLAN.md §7`](PLAN.md) — contribution starts here, not in Phase 12.

---

## 6. Standing conventions

Restated so this file is enough to work from. Full versions in
[`PLAN.md §2`](PLAN.md).

- **Predict before reading.** Commit predictions before probing.
- Every claim cites `file.hs:line`, and every doc footer records the commit it
  was written against (`git rev-parse --short HEAD`).
- Diagrams where structure matters. If you cannot draw it, you have not
  understood it.
- Explanation docs end with an **"In PostgREST"** section, including surprises.
- Reference docs that catalog anything are **scope ledgers**: every item
  `understood` / `planned(phase N)` / `out-of-scope(reason)`. No silent gaps.
- Questions get logged in `TODO.md`, not answered by guessing.
- One phase in flight. Never advance on red.
- Everything runs in Docker.

---

## 7. Re-syncing against upstream

`src/` moves; your line references rot. Re-sync **at phase boundaries only** —
continuous re-syncing turns the study into upstream-watching.

At a boundary: `git log --oneline <last-synced-commit>..HEAD -- src/` for the
modules you documented. If nothing touched them, update the footer commit and
move on. If something did, read the diff — a diff against code you already
understand is the cheapest learning in the whole project, and it is exactly the
skill Phase 12 needs.

---

## 8. When you're stuck

In rough order of yield:

1. Re-read the Haskell with a *specific* question. Vague re-reading produces the
   feeling of progress and nothing else.
2. `grep` the [`CHANGELOG.md`](../CHANGELOG.md) — 79 KB of "why is it like this".
3. `git log -p -- src/PostgREST/<Module>.hs` — the history usually explains the
   shape better than the current state does.
4. Find the upstream PR; read the review thread.
5. Check [`test/spec/`](../test/spec/) for an assertion covering it.
6. Ask upstream. A well-minimized question about why a behaviour exists is
   welcome, and is itself a contribution.

What not to do: conclude "it just does that" and move on. That sentence is where
understanding stops and cargo-culting starts.
