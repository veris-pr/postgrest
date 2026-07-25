# PREREQUISITES — pipeline (phase 1)

Take this before opening phase 1. Each box is something you can do **unaided** —
no notes, no searching. Each points at the [`../../READING.md`](../../READING.md)
level that teaches it.

Distinct from [`TOREAD.md`](TOREAD.md): this is what you must already understand
*before* starting; TOREAD is what you read *while* building.

---

## Working prerequisites

- [ ] **Phase 0 is green.** `probe run corpus/phase-0/` passes, including all four
      self-test verdicts, and `probe trace` shows a response beside its SQL.
- [ ] The real binary builds and `nix-shell --run postgrest-test-io` passes.
- [ ] [`../../PREREQUISITES.md`](../../PREREQUISITES.md) — the project-wide gate —
      is fully checked.

## Reading Haskell — the real gate for this phase

Phase 1 is 450 lines of Haskell reading. If this section is shaky, the phase will
feel impossible for reasons that have nothing to do with PostgREST.

- [ ] You have finished chapters 1–8 of Hutton, or the equivalent CIS 194
      assignments. → [level 1](../../READING.md#level-1--reading-haskell)
- [ ] You can read a `data` declaration with several constructors and say what
      values the type can hold. → level 1
- [ ] You can read a `where` clause and understand that it is scoped to the
      function above it. → level 1
- [ ] You can read `do` notation and say roughly what is sequenced. → level 1
- [ ] You know `<$>`, `<*>`, `>>=`, `&`, and `.` by sight, well enough not to stop
      at each one. → level 1, *Typeclassopedia*
- [ ] You know that upstream sets `NoImplicitPrelude` and imports `Protolude`, and
      you have looked at `protolude`'s module list. → level 1
- [ ] **Self-test:** narrate [`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs)
      (121 lines, pure) out loud. If you cannot, spend another week on level 1
      before opening this phase. This is the cheapest place in the whole project to
      discover that.

You do **not** need: monad transformers as a topic, lens, or type-level
programming. `ExceptT` and `WriterT` appear in `App.hs` and you will learn those two
constructs in place, from that one use site.

## HTTP

- [ ] You can explain what a preflight request is and what makes one necessary.
      → [level 6](../../READING.md#level-6--http-as-a-contract)
- [ ] You can state what `Vary` is for and what breaks without it. → level 6
- [ ] You can construct a request with arbitrary headers using `curl` and read the
      raw response. → level 6

## Python and async

- [ ] You can write an ASGI application by hand — the three-argument callable —
      without a framework. → [level 0](../../READING.md#level-0--the-python-you-will-lean-on)
- [ ] You can explain the order ASGI middleware wraps in, and why it reads
      backwards from how it is added. → level 0, Starlette docs
- [ ] You can bind a unix domain socket in Python and explain what happens when the
      socket file already exists. → level 0
- [ ] You can install a signal handler and say what is and is not safe to do inside
      one. → level 0

## Concepts specific to this module

- [ ] You can explain what a **composition root** is, and why finding one is the
      fastest way into an unfamiliar codebase.
- [ ] You can explain why a server might re-read its configuration on every request
      rather than at startup — before reading upstream's answer.
- [ ] You can state the difference between 501 and 500, and why a rebuild needs
      them distinct.

---

## If several boxes are unchecked

The Haskell section is the one that matters; everything else is quick to close. Do
not start phase 1 planning to learn Haskell alongside it — the reading and the
building compete for the same attention and the reading loses, which produces the
worst outcome available: code that works and a map you do not have.
