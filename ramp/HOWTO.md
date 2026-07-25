# HOWTO — the outer loop

How to run a phase, how to resume when you have forgotten everything, and what to
do when the port and the real binary disagree.

Per-module work orders live in `modules/<module>/HOWTO.md`. This file is the loop
those sit inside.

---

## Running a phase

```
  0. GATE      modules/<module>/PREREQUISITES.md — every box, honestly
  1. ORIENT    PLAN.md §5 for this phase · modules/<module>/README.md
  2. PREDICT   write down what you expect, before reading
  3. READ      modules/<module>/TOREAD.md, in its order
  4. BUILD     modules/<module>/TODO.md, top to bottom, one commit per item
  5. VERIFY    probe run — this phase's corpus, then all earlier phases
  6. DOCUMENT  every doc in docs/<module>/README.md off `planned`
  7. CLOSE     exit criteria in PLAN.md §5 · re-sync `In PostgREST` sections
```

Step 0 is a real gate. Starting a phase whose prerequisites are unmet is how
phases stall in ways that look like the code being hard.

Step 5 runs the **whole** corpus, not just the current phase's. Phase 5 breaking
phase 3 is common, and finding out two phases later is expensive.

---

## Standing conventions

Restated from [`PLAN.md`](PLAN.md) §2 because these are the ones you will violate
by accident:

- **One phase in flight.** Two half-phases is zero phases.
- **One TODO item = one commit**, with its test in the same commit.
- **Never an f-string in SQL.** Always a `Fragment` carrying `(text, params)`.
  This is not style; it is the security boundary.
- **`NOT-IMPLEMENTED` is a verdict, not a skip.** Never make a case pass by
  removing it or marking it skipped.
- **Never hand-write an expected output.** `probe record` it from an oracle.
- **A phase with `planned` docs is open**, regardless of test status.
- Commits: `ruff check` and `mypy --strict` clean before committing.

---

## Resuming cold

You have been away three weeks and remember nothing. In order:

1. `git log --oneline -15` — what was last finished.
2. `grep -rn '\[ \]' modules/*/TODO.md | head` — the first unchecked item is
   where you are.
3. `probe run --all` — is the tree actually green? If not, fix that before
   reading anything.
4. Open `modules/<module>/README.md` for the module owning that item, and its
   `HOWTO.md` at the matching step.
5. Re-read your own most recent `docs/<module>/explanation/*.md`. You wrote them
   for exactly this moment; if they do not restore your understanding, that is
   feedback about the docs, and fixing them is the first task.

Do not start a new phase to regain momentum. Finish the open item.

---

## The divergence protocol

`probe run` reports `DIVERGENT`. Follow this in order — the ordering matters,
because steps 1 and 2 catch most of them and cost minutes, while step 4 costs
hours.

**1. Suspect the harness first.** Is the difference legitimate — a `Date` header,
a `Server-Timing` value, JSON key order, a connection id? If so it is a
normalization bug, not a parity bug. Fix
[`probe/normalize.py`](probe/normalize.py), add its unit test, re-run.

**2. Minimize.** Cut the request down until removing anything else makes the
divergence disappear. Fewer filters, one column, one row, no embedding. A
minimized case is usually self-explaining.

**3. Pin it with a case.** Add the minimized request to the corpus in the current
phase's directory, with your prediction in `predicted:`. It stays there forever,
so this divergence cannot silently return.

**4. Read the source.** Not the docs, not your port — the upstream source that
produces the real behaviour. `probe trace` to see the SQL the binary generated.
Find the specific line that explains the difference and note its path and line
number in the case file's `learned:` field.

**5. Fix the port.** Then re-run the whole corpus, because the fix may have moved
something else.

**6. Write it down if it was interesting.** If the answer surprised you, it
belongs in an explanation doc's `In PostgREST` section. Surprises are the
highest-value material this process produces and they are forgotten within days.

### When the oracles disagree with each other

Verdict `ORACLE-DISAGREEMENT`: the binary does one thing and upstream's io suite
or upstream's docs say another. This is **not** your bug.

1. Move the case to `probe/corpus/quarantine/` with both observed behaviours
   recorded.
2. Establish which is authoritative by reading the source. The source wins over
   the docs, always.
3. If the *docs* are wrong: that is a documentation bug, and a doc fix is the
   easiest legitimate first contribution to this project. See
   [`PLAN.md`](PLAN.md) §7.
4. If the *binary* looks wrong: minimize it further, check the issue tracker for
   an existing report, and consider filing one.
5. Either way, the port follows the binary, and the case file records why.

**Write the report yourself.** Issue text and PR descriptions are covered by
upstream's AI policy ([`PLAN.md`](PLAN.md) §8).

---

## Checking the scaffold is still coherent

Run these when something feels stale — after a phase boundary, or after upstream
is pulled.

**Every upstream module is claimed by exactly one ramp module.** The map in
[`README.md`](README.md) asserts this; verify it rather than trusting it:

```bash
find ../src/PostgREST -name '*.hs' | wc -l    # expect 57
grep -c 'Ports:' $(find pyrest -name '*.py')  # every non-package stub has one
```

**Every stub still points at a file that exists.** A `Ports:` line naming a
deleted or renamed upstream module is the first sign of drift:

```bash
grep -rho 'Ports:.*' pyrest probe \
  | sed 's/Ports:  *//' | tr ',' '\n' | sed 's/^ *//' \
  | grep -v '^-$' | sort -u \
  | while read -r f; do [ -e "../$f" ] || echo "MISSING: $f"; done
```

**Every relative link resolves.** Broken links accumulate silently:

```bash
grep -rhoE '\]\([^)#][^)]*\.(md|hs|py|rst|toml|nix)\)' . \
  | sed 's/](//;s/)$//' | sort -u | head -50
```

(Resolve each against the file it appears in; a quick script beats doing it by
hand once there are more than a handful.)

**Everything still imports.**

```bash
python -c "import pkgutil, importlib, pyrest, probe; [importlib.import_module(m.name) for m in pkgutil.walk_packages(pyrest.__path__, 'pyrest.')]"
```

---

## Building and running the real binary

The binary is the primary oracle, so this has to work before phase 0 closes.
Upstream's environment is Nix-based; see [`nix/README.md`](../nix/README.md).

```bash
nix-shell --run "postgrest-test-io"      # upstream's black-box suite
nix-shell --run "postgrest-test-spec"    # upstream's Haskell suite
```

Both bring up their own temporary database. Read
[`test/io/postgrest.py`](../test/io/postgrest.py) to see how the binary is
launched and waited on, and copy that in [`probe/adapter.py`](probe/adapter.py)
rather than inventing your own.

Point the io suite at the port instead of the binary by putting the port's
console script first on `PATH` — that is the whole trick, and it works because
[`test/io/config.py`](../test/io/config.py) resolves the binary with
`shutil.which("postgrest")`.

---

## When you are stuck

In this order, and the order is deliberate:

1. **Read the source again.** Most stuckness is a wrong assumption about upstream
   behaviour, and the answer is in `../src/PostgREST/`.
2. **`probe trace`.** See the actual SQL. Half of phase 5's confusion dissolves
   here.
3. **Minimize.** Delete parts of the request until it is trivially small.
4. **Read a merged PR** touching that module. Someone has already explained it in
   a review comment.
5. **Write the question down as if for an explanation doc.** Forcing it into a
   sentence resolves it more often than it has any right to.
6. **Move on and mark it.** Add `TODO(stuck): <question>` and take the next TODO
   item. Do not open a new phase.

What not to do: guess and move on without a case pinning the guess. An unpinned
guess is indistinguishable from understanding until phase 5, when it is expensive.
