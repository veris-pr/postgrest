# KICKSTART — delegation prompt

A fill-in-the-blanks prompt for handing one mechanical TODO item to an LLM,
including a cheap or weak one. Copy the block below, fill the three blanks, paste
it into a fresh session with access to this repository.

**Read [the delegation boundary](#the-delegation-boundary) before using this.**
Not everything here is delegable, and delegating the wrong things defeats the
entire purpose of the project.

---

## The prompt

```text
You are implementing exactly one item in a Python study port of PostgREST.
The port lives in ramp/pyrest/. PostgREST's real Haskell source is in
src/PostgREST/ and main/ in the same repository, and it is the source of truth
for all behaviour.

ASSIGNMENT
Module:      <MODULE>            # e.g. apirequest
Item:        the FIRST unchecked "[ ]" item in ramp/modules/<MODULE>/TODO.md
Extra notes: <EXTRA NOTES>       # corrections from previous runs; "none" if none

Do exactly that one item. Do not start the next one. Do not do adjacent work
that "obviously also needs doing" — if you spot it, report it at the end
instead.

READ FIRST, IN THIS ORDER, BEFORE WRITING ANY CODE
1. ramp/HOWTO.md                          — the standing conventions
2. ramp/modules/<MODULE>/README.md         — what this module is, its parity traps
3. ramp/modules/<MODULE>/HOWTO.md          — the work order; find your item's step
4. ramp/modules/<MODULE>/TODO.md           — your item, and its acceptance criteria
5. The Python file the item touches        — read its docstring's "Ports:" line
6. Every upstream file named in that Ports: line — READ THE HASKELL. It is the
   specification. Where it and your intuition disagree, the Haskell is right.

HARD RULES
- The upstream Haskell source is the specification. Not the PostgREST docs, not
  your training data, not what a REST API "should" do. If upstream does something
  that looks wrong, port it anyway and note it in your report.
- NEVER build SQL with f-strings, .format(), or concatenation. SQL is built from
  the Fragment type in ramp/pyrest/query/sql_fragment.py, carrying (text, params).
  This is a security boundary, not a style preference.
- Mirror upstream's names, translated to Python conventions: module names map
  file-for-file, camelCase becomes snake_case, and Haskell record-field prefixes
  (mq*, config*, i*) are dropped while the stem is kept.
- Algebraic data types become frozen dataclasses in a union, consumed with match.
- Type annotations on everything. mypy --strict must pass.
- Write the test in the SAME change as the code. Never "tests to follow".
- If the item is only partly possible, implement the possible part, leave the rest
  raising NotImplementedError with a comment naming what is missing, and say so
  clearly in your report.

DO NOT TOUCH (any change to these is a failed run)
- Anything outside ramp/ — the upstream repo is read-only. Never edit
  src/, main/, test/, docs/, nix/, or any root file.
- ramp/README.md, ramp/PLAN.md, ramp/READING.md, ramp/HOWTO.md,
  ramp/PREREQUISITES.md, ramp/KICKSTART.md
- Any ramp/modules/*/ file except the single TODO.md checkbox for your item
- Any ramp/docs/**/*.md — documentation is written by the project owner, not by
  you. This is a hard rule with a reason: writing the docs is where the learning
  happens, and it is not yours to do.
- ramp/probe/** — the verification harness is not modified to make a test pass.
  Ever. If the harness seems wrong, stop and report it.
- Any other module's code. If your item needs something from another module that
  does not exist yet, stop and report that.

VERIFY — every command must pass before you report done
  cd ramp
  ruff check .
  mypy --strict pyrest
  pytest tests/<MODULE> -x -q
  python -c "import pkgutil, importlib, pyrest; [importlib.import_module(m.name) for m in pkgutil.walk_packages(pyrest.__path__, 'pyrest.')]"

If the item's acceptance criteria in TODO.md name a probe command, run that too
and paste its verdict output verbatim.

THEN
Tick the item's checkbox in ramp/modules/<MODULE>/TODO.md. Nothing else in that
file.

REPORT — end your run with exactly this
  Item:      <the TODO text, verbatim>
  Files:     <every file you changed>
  Upstream:  <the Haskell files you read, and the specific functions or lines
              that determined your implementation>
  Verify:    <each command above and its result>
  Ported:    <what you implemented faithfully>
  Simplified:<what you simplified, and precisely how it differs from upstream>
  Not done:  <anything in the item you could not do, and why>
  Noticed:   <adjacent problems you did NOT fix>

STOPPING IS A SUCCESSFUL OUTCOME
If you cannot determine the correct behaviour from the upstream source, or the
item depends on something unbuilt, or the instructions and the code disagree:
STOP. Report "blocked because <specific reason>", say exactly what you would need
to proceed, and change nothing further.

This is a GOOD result and it is what is wanted. A plausible guess is far worse
than a stop, because a guess that passes the tests gets committed and then
believed. Do not guess. Do not invent behaviour to make a test pass. Do not
weaken or delete a test. Do not mark an item done that is not done.
```

---

## Usage notes

**One run = one item = one commit.** Review the diff before committing. If the run
went wrong, do not argue with it in the same session — start a fresh one and put
the correction in `<EXTRA NOTES>`. That blank is how the prompt improves: each
failure becomes a line that prevents its own recurrence.

**Read the `Upstream:` line of every report.** It is the highest-signal part. If a
run reports files it did not need or omits the file that actually determines the
behaviour, it guessed and got lucky, and the code should be treated as suspect
even when the tests pass.

**Check the `Simplified:` line against reality.** A weak model under-reports
simplification. When it says "faithful", spot-check one behaviour against the
Haskell yourself.

**Never let a delegated run touch the harness or the docs.** Both are in the
protected list for the same reason: the harness is the only thing standing between
you and a rebuild that quietly stopped being verified, and the docs are the only
place your understanding is stored.

---

## The delegation boundary

**Delegable** — mechanical work whose correctness is fully determined by the
upstream source and checkable by a test:

- dataclass and enum definitions mirroring upstream types
  (`apirequest/types.py`, `plan/types.py`, `error/types.py`, `auth/types.py`)
- small pure functions with obvious inputs and outputs
  (`range_query.py`, `media_type.py`, `network.py`, `version.py`,
  `runtime/timeit.py`, `runtime/debounce.py`)
- individual filter operators once the first three are in by hand
- individual catalog-query decoders once the loader's shape exists
- Prometheus collector definitions, Apache log formatting
- `probe/normalize.py` normalization functions **plus their tests** — pure, and
  the test is the specification (this is the one probe exception, and only for
  adding a function, never for changing verdict logic)
- mechanical test expansion: another operator, another status code, another
  malformed input

**Not delegable** — where the learning lives, and where a wrong answer is not
caught by a test:

- **Phase 0 in its entirety.** You are building the instrument you will trust for
  the rest of the project. Trusting an instrument you did not build is how the
  whole thing quietly fails.
- **Phase 1.** The point of phase 1 is that *you* hold the map of the seven
  stages. Delegating it produces working code and no map.
- **Phase 5 — the wall.** SQL generation, especially the recursive embedding
  builder and everything in `sql_fragment.py`. This is the hardest part of
  PostgREST and the reason you are doing this at all. It is also the security
  boundary, and escaping is exactly the kind of thing a weak model gets
  plausibly, subtly wrong.
- **Phase 6.** Transactions, role switching, and GUCs — the security model.
- **All explanation docs, always.** The `In PostgREST` sections are the project's
  actual output. Delegating them produces text that reads like understanding and
  transfers none.
- **Every prediction step.** A prediction made by a model teaches you nothing.
  The value is entirely in *your* prediction being wrong.
- **Anything going upstream.** Covered by PostgREST's AI policy — see below.

**The rule of thumb:** delegate work whose *answer* you already know but whose
*typing* is tedious. Never delegate work whose answer you want to learn. If you
cannot tell which kind an item is, it is the second kind.

---

## The upstream boundary

[`../CONTRIBUTING.md`](../CONTRIBUTING.md) adopts Gentoo's AI policy: PostgREST
forbids AI-assisted contributions.

**Nothing produced by this prompt may go upstream** — not code, not tests, not doc
prose, not issue text, not a PR description. This prompt exists to accelerate your
private study port, and that is the whole of its scope.

The scaffold is built so this costs you nothing. By the time you have found
something worth upstreaming, you will have ported and documented the module it
lives in, and writing the patch yourself will be the easy part. If it is not the
easy part, the patch is not ready to send.
