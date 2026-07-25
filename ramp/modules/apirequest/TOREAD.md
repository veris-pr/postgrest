# TOREAD — apirequest (phase 3)

Read in this order, each block immediately before the work it makes concrete.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before predicting

Nothing new. Write the BNF from what using PostgREST has taught you. Reading first
destroys the artifact.

## Before reading `Types.hs`

**Project docs:** [`docs/references/api/`](../../../docs/references/api/) — the
user-facing description of the DSL you are about to formalise. Read the tables/views
and the resource-embedding pages. This is the *intended* grammar; the source is the
*actual* grammar, and the gap between them is worth noting as you go.

## Before writing the parser

**Curriculum:** [level 3](../../READING.md#level-3--parsers-and-grammars)

| Read | For |
|---|---|
| Nystrom, *Crafting Interpreters* ch 4 (scanning) | the token layer you will write first |
| ch 5 (representing code) | why the AST shape matters more than the parser |
| ch 6 (parsing expressions) | recursive descent with precedence |
| Leijen & Meijer, *Parsec* (paper) | **what `try` does and costs.** Upstream's `try` placement is semantic, not stylistic |
| Hutton & Meijer, *Monadic Parser Combinators* | the idea from first principles; optional if the Parsec paper landed |
| `parsec` docs on Hackage | per-combinator, as you meet them in the source |

**Support:** Hypothesis docs ([level 9](../../READING.md#level-9--testing-culture))
— the strategies for recursive structures specifically. You will use this on the
parser and again in phase 5.

## Reading the source — order matters

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) | 279 | **the vocabulary.** Read completely before anything else; it is the map |
| 2 | [`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs) | 121 | pure and small; your warm-up port, and it also computes `Content-Range` |
| 3 | [`MediaType.hs`](../../../src/PostgREST/MediaType.hs) | 209 | the media-type vocabulary. Note negotiation is *not* here |
| 4 | [`Preferences.hs`](../../../src/PostgREST/ApiRequest/Preferences.hs) | 291 | every `Prefer` token, and the `timezone` dependency on the schema cache |
| 5 | [`Payload.hs`](../../../src/PostgREST/ApiRequest/Payload.hs) | 138 | body decoding, and the comment on why raw bytes are cached (PR #1005) |
| 6 | [`QueryParams.hs`](../../../src/PostgREST/ApiRequest/QueryParams.hs) — imports + error handling | 864 | first pass: how errors are represented, since you decide that before the grammar |
| 7 | `QueryParams.hs` — the leaf parsers | | fields, JSON paths, casts, literals |
| 8 | `QueryParams.hs` — filters and logic trees | | recursion, and every `try` |
| 9 | `QueryParams.hs` — `select` | | nesting, aliases, hints, spread, aggregates |
| 10 | [`ApiRequest.hs`](../../../src/PostgREST/ApiRequest.hs) | 197 | assembly and `Action` dispatch. **Last** — it makes sense only after 1–9 |

The four-pass split on `QueryParams.hs` is the method. 864 lines read linearly is a
slog; read as "errors, leaves, recursion, select" it is four tractable readings that
each answer a question.

**Do not follow calls into `Plan.hs`.** When you see a `SelectItem` consumed, note it
and stop. That is phase 4, and descending now merges the two phases.

## Before the operator work

**Upstream source:** [`Query/SqlFragment.hs`](../../../src/PostgREST/Query/SqlFragment.hs)
— **skim only**, to see what each operator becomes in SQL. Do not port any of it;
that is phase 5. The point is to understand why the operator families differ.

**Upstream tests, as specification:**

- [`test/spec/Feature/Query/QuerySpec.hs`](../../../test/spec/Feature/Query/QuerySpec.hs)
  — the largest behavioural spec; skim for operator coverage
- [`test/spec/Feature/Query/AndOrParamsSpec.hs`](../../../test/spec/Feature/Query/AndOrParamsSpec.hs)
  — logic trees
- [`test/spec/Feature/Query/JsonOperatorSpec.hs`](../../../test/spec/Feature/Query/JsonOperatorSpec.hs)
  — `->` and `->>`
- [`test/spec/Feature/Query/UnicodeSpec.hs`](../../../test/spec/Feature/Query/UnicodeSpec.hs)
  — non-ASCII identifiers
- [`test/spec/Feature/Query/Preferences/`](../../../test/spec/Feature/Query/Preferences/)
  — `Prefer` behaviour

Read these for **behavioural intent** and log anything you port into
[`../../probe/corpus/MANIFEST.md`](../../probe/corpus/MANIFEST.md). Assertions about
upstream's internals are not portable — see the rule in that file.

## Before `payload.py`

**Curriculum:** Python `csv` docs. **Upstream source:** the `cassava` docs on
Hackage, briefly, for what upstream's CSV decoder accepts — quoting and embedded
newlines especially.

## Alongside — start now, needed at phases 4 and 5

[level 4](../../READING.md#level-4--relational-thinking-and-sql-generation) —
Fontaine, *The Art of PostgreSQL*, and the PostgreSQL manual on `LATERAL` and JSON
functions. Phase 5 is the wall and it is the one phase where arriving prepared
visibly changes how long it takes. Start now; phase 4 will not leave you room.

---

## Prerequisite scaffold docs

Your own, required reading before building:

- [`docs/pipeline/explanation/seven-stages.md`](../../docs/pipeline/README.md) —
  this module is stage 2; its output type is the boundary you recorded.
- [`docs/schemacache/explanation/relationship-inference.md`](../../docs/schemacache/README.md)
  — why embedding in `select=` cannot be resolved here.
- [`docs/probe/how-to/add-a-case.md`](../../docs/probe/README.md) — this phase adds
  more corpus cases than the previous three combined.

If any of these fails to restore your understanding, fixing it is the first task of
this phase, before any code.

---

## Docs you will write

Phase 3 is open until all eight are off `planned` in
[`../../docs/apirequest/README.md`](../../docs/apirequest/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `why-a-hand-written-parser.md` | explanation | That this is a real grammar; what a split-based parser cannot do. Your §0 BNF versus the real one. `In PostgREST` section. |
| `parse-versus-resolve.md` | explanation | The phase-3/phase-4 line, with an error that belongs on each side. Phase 4 requires this as prerequisite reading. |
| `query-grammar.md` | reference | The real BNF, derived from `QueryParams.hs`, citing it. |
| `operators.md` | reference | **Scope ledger:** all four families, every member, SQL produced, port status. |
| `prefer-header.md` | reference | **Scope ledger:** every token and value. |
| `select-modifiers.md` | reference | Casts, aliases, JSON paths, spread, aggregates, hints. |
| `add-an-operator.md` | how-to | Write after the *third* operator — that is when you have re-derived the procedure twice. |
| `parse-a-hostile-query-string.md` | tutorial | **Last.** Tested from a clean checkout. |

Both explanation docs are yours and never delegated
([`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary)).
