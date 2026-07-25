# HOWTO — apirequest

Phase 3. Gate: [`PREREQUISITES.md`](PREREQUISITES.md) · Reading:
[`TOREAD.md`](TOREAD.md) · Checklist: [`TODO.md`](TODO.md)

Partly delegable: individual operators after the first three are in by hand, and
mechanical test expansion. The parser's structure is not.

---

## 0. Predict

Before reading `QueryParams.hs`:

1. Write the grammar of `select=` in BNF as you *believe* it to be, from having used
   PostgREST. Include nesting, aliases, casts, and JSON paths.
2. What should `?select=)))` return — which status, which code?
3. Does `?id=eq.` mean "equals empty string" or is it an error?
4. Can `and=` nest inside `or=`? Arbitrarily deep?

Keep the BNF. In step 8 you compare it against the real grammar, and the diff is
this phase's most valuable artifact.

## 1. Read `Types.hs` first

279 lines of pure vocabulary and the map for everything else. Note the four operator
families and *why* they are separate — `QuantOperator` takes `any`/`all` and
`SimpleOperator` does not, which is a real constraint the type system carries.

*Verify:* you can list all four families and their members without looking.

## 2. `types.py`

Port the vocabulary as frozen dataclasses and enums. Keep the four operator families
as four types.

*Gotcha:* the temptation to flatten operators into one enum is strong and it silently
loses the `any`/`all` constraint. Don't.

*Verify:* `mypy --strict` clean; a `match` over the union is exhaustive.

## 3. `range_query.py` — the warm-up

121 lines, pure, no parsing machinery. Port it fully, including the `Content-Range`
computation that phase 7 will consume.

*Verify:* `Range: 0-9`, `Range: 10-`, an unsatisfiable range, and the
`limit`/`offset` equivalents. Compare against the binary for each.

## 4. `media_type.py`

The enum and its parsing. Leave negotiation alone — that is
[`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs) and phase 4.

*Verify:* every media type upstream knows has a ledger row in
`reference/select-modifiers.md` or its own reference doc, with a status.

## 5. `preferences.py`

Every `Prefer` token: `count`, `return`, `resolution`, `handling`, `tx`,
`max-affected`, `timezone`.

*Verify:* multiple tokens in one header, repeated headers, unknown tokens (which
have defined behaviour under `handling=strict` versus `lenient` — check it),
`Preference-Applied` echo shape recorded for phase 7.

*Gotcha:* `timezone=` needs `dbTimezones` from the schema cache. That is this
module's only cache dependency and it is easy to miss.

## 6. `payload.py`

JSON object, JSON array, CSV, urlencoded form. Keep the **raw bytes** alongside the
parsed value — upstream does, citing PR #1005 for large-payload cost.

*Verify:* CSV column order comes from the header row; a JSON array of objects with
differing keys behaves as upstream's does (this has defined behaviour; read it).

## 7. `query_params.py` — the bulk of the phase

Build a real parser. Recursive descent over a scanner, or a small combinator layer —
either is fine, but it must be a parser with a grammar you can state.

Order within the file: scanner → field/JSON-path → cast → single filter → logic tree
→ order → select (with nesting) → the top-level assembly.

*Verify at each sub-step*, not at the end. `probe run` a case per construct as you
add it.

*Gotcha — error messages.* Upstream surfaces Parsec's position and expectation. Your
parser must produce comparable messages, so decide your error representation *now*,
before the grammar grows, rather than retrofitting positions later.

*Gotcha — `try` and backtracking.* Read the Parsec paper's treatment
([`TOREAD.md`](TOREAD.md)). Where upstream uses `try`, it is accepting input that
would otherwise be rejected after partial consumption. Missing one changes the
accepted language in ways no single test reveals.

*This is where Hypothesis earns its place.* Property: any string the parser accepts
must round-trip through your AST printer to something the parser accepts identically.
Random input finds what your examples will not.

## 8. Compare your BNF against reality

Take the grammar you wrote in §0 and the grammar you now know. Write down every
difference. This becomes `reference/query-grammar.md` and
`explanation/why-a-hand-written-parser.md`.

## 9. `__init__.py`

Assemble, and dispatch `Action` from path and method — including that `OPTIONS`, the
root endpoint, and RPC are distinct actions rather than method special cases.

*Verify:* `probe run corpus/phase-3/` — every operator, hostile input, every
`Prefer` token.

## 10. Documentation

- `explanation/why-a-hand-written-parser.md`
- `explanation/parse-versus-resolve.md` — which errors belong on which side of the
  phase-3/phase-4 line
- `reference/query-grammar.md` — the real BNF
- `reference/operators.md` — ledger, all four families
- `reference/prefer-header.md` — ledger
- `reference/select-modifiers.md`
- `how-to/add-an-operator.md` — write it *after* adding the third operator, which is
  when you have re-derived the procedure twice
- `tutorials/parse-a-hostile-query-string.md`

---

## Done when

[`TODO.md`](TODO.md) complete, plus [`../../PLAN.md`](../../PLAN.md) phase 3:

- every operator in the ledger has a status and a corpus case
- malformed input matches the binary's PGRST code **and message**
- `Prefer` parsing matches for every ledger token
- you can parse a novel query string on paper and the parser agrees

## Gotchas worth a day each

**Do not write a regex parser.** It will pass your first thirty cases and then fail
permanently on nesting. The nesting is not incidental — embedded resources are
PostgREST's headline feature.

**Decide the error representation before the grammar grows.** Positions and
expectations retrofitted into a working parser mean rewriting it.

**Percent-decoding position is a correctness issue, not a detail.** Decode at the
wrong point and `%2C` becomes a delimiter. Find where upstream decodes and match it
exactly.

**Schema-blindness is a discipline.** The moment you reach for the schema cache to
decide something here, you have merged phase 3 into phase 4 and lost the separation
that makes both tractable. If you cannot decide something without the schema, that
decision belongs in `Plan`.
