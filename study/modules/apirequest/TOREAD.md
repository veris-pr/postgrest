# TOREAD — apirequest

Phase 3's reading slice.

---

## Before predicting (stage 1)

**Your own earlier docs:**
- [`../../docs/pipeline/reference/rejection-points.md`](../../docs/pipeline/reference/rejection-points.md)
  — this module is rejection point 1.
- [`../../docs/schemacache/reference/relationship-kinds.md`](../../docs/schemacache/reference/relationship-kinds.md)
  — embed syntax names relationships.

**External:**
- postgrest.org — "Tables and Views", "Resource Embedding", "Horizontal
  Filtering". The user-facing surface, which is what you are writing a grammar
  *from* at this stage. Its gaps are the point.

---

## Before `Types.hs` (stage 2)

**From [`../../READING.md`](../../READING.md):**
- *Level 0 — Haskell*: recursive ADTs. If `LogicTree` does not read cleanly, do
  the tree exercises in CIS 194 before continuing — it is a two-hour fix for a
  problem that otherwise lasts the whole phase.

**Source:**
- [`ApiRequest/Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) — all 279
  lines.

---

## Before `QueryParams.hs` (stage 3)

**From [`../../READING.md`](../../READING.md):**
- *Level 3 — Parsing*: Nystrom, *Crafting Interpreters*, Part I and the parsing
  chapters of Part II. Recursive descent and precedence.
- *Level 3*: Mark Karpov's *megaparsec* tutorial — one sitting. It makes the
  combinator style legible, which is worth more here than any amount of
  re-reading the Haskell.

**Source:**
- [`ApiRequest/QueryParams.hs`](../../../src/PostgREST/ApiRequest/QueryParams.hs)
  — one syntactic form at a time. Never linearly.

---

## Before the adversarial probing (stage 4)

**From this repository:**
- [`test/spec/Feature/Query/`](../../../test/spec/Feature/Query/) — read the
  assertions as prose. They state intent more plainly than the parser does, and
  they will suggest hostile inputs you would not have invented.
- [`test/io/test_io.py`](../../../test/io/test_io.py) — for the black-box style.

**From [`../../READING.md`](../../READING.md):**
- *Level 6 — Testing*: Hughes' talk, if you have not watched it. Adversarial
  input generation is exactly its subject.

---

## Before `Preferences.hs` (stage 5)

**From [`../../READING.md`](../../READING.md):**
- *Level 2 — HTTP*: RFC 7240, the `Prefer` header. Short, and it defines the
  echo contract PostgREST implements.

---

## Before `Payload.hs` (stage 6)

**From [`../../READING.md`](../../READING.md):**
- *Level 2*: RFC 9110 §8 — content negotiation and representation metadata. Body
  parsing is driven by `Content-Type`, and the negotiation rules matter.

---

## Alongside, when something surprises you

- [`CHANGELOG.md`](../../../CHANGELOG.md) — `grep` for the operator or modifier
  that surprised you. The query DSL has grown by accretion and most oddities have
  a dated entry explaining the case that forced them.
- `git log -p -- src/PostgREST/ApiRequest/QueryParams.hs`.

---

## Deliberately not yet

- `Plan.hs` — how the parsed structure is *resolved* is Phase 4. The boundary
  between the two is exactly what this phase is teaching; blurring it now costs
  you the lesson.
- `SqlFragment.hs` — Phase 5. It is tempting to jump straight from "here is a
  filter" to "here is the SQL", and skipping the planner leaves you unable to
  explain any embedding behaviour.

---

## Docs you will write

In [`../../docs/apirequest/`](../../docs/apirequest/):

| Doc | Quadrant | Why it exists |
|---|---|---|
| `query-grammar.md` | reference | **The main artifact.** The grammar exists nowhere else, including upstream |
| `parse-versus-resolve.md` | explanation | The stage boundary; answers most "why this error code" questions |
| `why-a-hand-written-parser.md` | explanation | The trade, evidenced by error quality |
| `operators.md` | reference | Scope ledger: every operator and its URL token |
| `prefer-header.md` | reference | Scope ledger: every dimension and whether it is echoed |
| `select-modifiers.md` | reference | Scope ledger: casts, aliases, hints, spreads, aggregates |

**`query-grammar.md` is required reading for Phases 4 and 5**, and it is the most
likely of your documents to be worth contributing upstream.
