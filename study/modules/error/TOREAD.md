# TOREAD — error

Phase 7's reading slice (second half). Almost entirely source and your own notes.

---

## Before predicting (stage 1)

**Your own earlier docs — this module catalogues what they described:**
- [`../../docs/pipeline/reference/rejection-points.md`](../../docs/pipeline/reference/rejection-points.md)
- [`../../docs/plan/reference/planner-errors.md`](../../docs/plan/reference/planner-errors.md)
  — a partial ledger already; this phase completes it
- [`../../docs/apirequest/explanation/parse-versus-resolve.md`](../../docs/apirequest/explanation/parse-versus-resolve.md)

**Your probe corpus:** every `DIVERGENT` and every deliberate failure from phases
1, 3, 4, and 6. You have already caused most of these errors; the predictions
should be informed by that, not by fresh guessing.

---

## Before `Error/Types.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 0 — Haskell*: nothing new, but exhaustive constructor enumeration over a
  large sum type is the skill in use. If you have been skimming ADTs, this is
  where it costs you.

**Source:**
- [`Error/Types.hs`](../../../src/PostgREST/Error/Types.hs) — all 138 lines.

---

## Before `Error.hs` (stage 3)

**Source:**
- [`Error.hs`](../../../src/PostgREST/Error.hs) — constructor by constructor,
  never linearly.

**From this repository:**
- [`test/io/__snapshots__/`](../../../test/io/__snapshots__/) — recorded error
  responses. These are the byte-for-byte contract, and they are the fastest way
  to see the exact message text without deriving it from templates.
- [`test/spec/`](../../../test/spec/) — `grep` for `PGRST`. The assertions state
  which code is expected where.

---

## Before reproducing (stage 4)

**External:**
- postgrest.org — the errors reference page. Read it *now*, with your own
  checklist in hand, and diff the two. Gaps in either direction are findings:
  documented codes that do not exist, and existing codes that are not documented.
  This is the single most likely contribution in the entire study.

---

## Before the anonymous/authenticated study (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 4 — Security*: OWASP's material on information disclosure through error
  messages. Short, and it frames what PostgREST is defending against.

**Your own earlier docs:**
- [`../../docs/maintx/explanation/how-rls-sees-the-jwt.md`](../../docs/maintx/explanation/how-rls-sees-the-jwt.md)
  — authentication state reaches this module from there.

---

## Before raising from SQL (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 1 — PostgreSQL*: the PL/pgSQL manual on `RAISE`, including `USING
  MESSAGE`, `DETAIL`, `HINT`, and `ERRCODE`.

**Your own earlier docs:**
- [`../../docs/response/explanation/database-set-headers.md`](../../docs/response/explanation/database-set-headers.md)
  — combining the two mechanisms is the interesting result.

---

## Deliberately not yet

- `Auth/Jwt.hs` — the `JwtError` family renders here but is *produced* in Phase 8.
  Catalogue the rendering now; understand the causes next phase.

---

## Docs you will write

In [`../../docs/error/`](../../docs/error/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `pgrst-codes.md` | reference | **The main artifact.** Full scope ledger with reproductions — likely more complete than any existing reference |
| `error-families.md` | reference | Scope ledger: families and prefix ranges |
| `errors-carry-remediation.md` | explanation | Why 713 lines of error rendering is a design choice |
| `error-body-shape.md` | explanation | The four fields and what clients may rely on |
| `raise-a-structured-error-from-sql.md` | how-to | Application-defined error contracts in SQL |

**`pgrst-codes.md` is required reading for Phase 8**, where the `JwtError` family
gets its causes filled in.
