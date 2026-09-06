# TODO — apirequest

Order mirrors [`HOWTO.md`](HOWTO.md). `[delegable]` items may go to
[`../../KICKSTART.md`](../../KICKSTART.md).

## Predict

- [ ] Write a grammar for `select=` from the user-facing docs alone, before
      reading source. *Accept:* covers embeds, aliases, hints, casts, spreads,
      aggregates. Committed first. **Not delegable.**
- [ ] Write a grammar for the filter language including logic trees and negation.
      *Accept:* handles nesting; committed before reading.
- [ ] Predict error codes for the 10 malformed strings in `HOWTO.md §1`.
      *Accept:* each names a code and a rejecting stage.

## Read

- [ ] Read [`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) completely.
      *Accept:* you can name every constructor of `Operation`, `SelectItem`,
      `LogicTree` unaided.
- [ ] Draw how `Action`, `DbAction`, `Resource`, `Mutation`, `InvokeMethod`
      compose. *Accept:* a diagram; compare with `ActionPlan` in Phase 4.
- [ ] Follow `select=` through `QueryParams.hs`, ignoring all other forms.
      *Accept:* BNF-ish grammar with a combinator cited per production.
- [ ] Same for filters and logic trees. *Accept:* as above, including precedence.
- [ ] Same for `order=`. *Accept:* including `nulls` handling and direction.
- [ ] Same for the embed syntax, aliases, and hints. *Accept:* the alias-vs-hint
      distinction stated explicitly.
- [ ] Read [`Preferences.hs`](../../../src/PostgREST/ApiRequest/Preferences.hs).
      *Accept:* every dimension listed with what it changes.
- [ ] Read [`Payload.hs`](../../../src/PostgREST/ApiRequest/Payload.hs) and
      [`ApiRequest.hs`](../../../src/PostgREST/ApiRequest.hs). *Accept:* you can
      explain single-object vs array-of-one.

## Probe

- [ ] Adversarial corpus in `probe/corpus/phase-3/`: unbalanced parens at several
      depths, unicode identifiers, 50-level nesting, duplicate params, empty
      values, reserved words. *Accept:* ≥20 cases, predictions written first.
- [ ] For each: does it fail here, in Phase 4, or in PostgreSQL? *Accept:* a
      three-way classification, predicted then verified.
- [ ] Predict `Preference-Applied` for a three-preference request including one
      the server ignores. *Accept:* correct, and you can explain the silence.
- [ ] Determine where URL decoding happens and whether double-encoded input is
      handled once or twice. *Accept:* cited to source, confirmed by probe.

## Catalogue

- [ ] `[delegable]` `docs/apirequest/reference/operators.md` — scope ledger:
      every `SimpleOperator`, `QuantOperator`, `FtsOperator`, `IsVal`, with its
      URL token and citation. *Accept:* nothing omitted; exact tokens preserved.
- [ ] `[delegable]` `docs/apirequest/reference/prefer-header.md` — scope ledger of
      every `Prefer` dimension, its values, and whether it is echoed.
- [ ] `[delegable]` `docs/apirequest/reference/select-modifiers.md` — casts,
      aliases, hints, spreads, aggregates, JSON operators.

## Document

- [ ] `docs/apirequest/reference/query-grammar.md` — **the phase's main
      artifact**. A real grammar, a scope ledger, cited to source.
      *Accept:* a newcomer can build a three-level embedded query from it alone.
      **Not delegable.**
- [ ] `docs/apirequest/explanation/parse-versus-resolve.md` — why structure and
      meaning are separate stages, and how to tell which rejected a request.
      **Not delegable.**
- [ ] `docs/apirequest/explanation/why-a-hand-written-parser.md` — the trade
      against a generated parser, evidenced by the error messages it enables.

## Ledger

- [ ] What does `QueryParams.hs` accept that your grammar does not describe?
      *Accept:* each gap closed or marked out-of-scope with a reason.

## Contribution opportunity

- [ ] Any input that surprised you is, by definition, undertested. Propose test
      cases to [`test/spec/`](../../../test/spec/) in the project's style.
      *Accept:* a PR opened, or a note on why not.
- [ ] If the written grammar is clearer than what postgrest.org offers, that is a
      documentation contribution. *Accept:* an issue or PR, or a note.

## Open questions

- [ ] Is there a nesting depth limit, and if so where is it enforced?
- [ ] What happens with duplicate query parameters — first, last, or both?
- [ ] Do `limit`/`offset` and the `Range` header conflict, and which wins?
- [ ] Where exactly is percent-decoding applied, and how often?
