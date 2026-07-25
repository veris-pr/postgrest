# TODO — apirequest

Phase 3. Order follows [`HOWTO.md`](HOWTO.md). One item = one commit, test in the
same commit.

Delegable: individual operators after the first three are hand-written; mechanical
test expansion. **Not** the parser's structure or the error representation.

---

## Gate

- [ ] [`PREREQUISITES.md`](PREREQUISITES.md) fully checked
- [ ] Phase 2 green: `--dump-schema` matches, catalog-query ledger complete, docs done

## Predict

- [ ] Write the `select=` grammar in BNF as you believe it, committed before reading
      `QueryParams.hs` — *accept:* covers nesting, aliases, casts, JSON paths
- [ ] Answer [`HOWTO.md`](HOWTO.md) §0 questions 2–4
- [ ] After §8, commit the diff between your BNF and the real one
      — *accept:* the differences are enumerated, not summarised

## types.py

- [ ] `Action` union: `ActDb`, `ActRelationInfo`, `ActRoutineInfo`, `ActSchemaInfo`
      — *accept:* mirrors [`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs);
        `OPTIONS` and root are actions, not method special cases
- [ ] `Mutation`, `SelectItem`, `OrderTerm`, `Filter`, `LogicTree`, `Payload`
- [ ] **Four separate operator types:** `QuantOperator` (9), `SimpleOperator` (9),
      `FtsOperator` (4), trilean `is` values
      — *accept:* not flattened into one enum; a test proves `any`/`all` cannot be
        applied to a `SimpleOperator`
- [ ] `match` over the `Action` union is exhaustive under mypy

## range_query.py — warm-up

- [ ] `Range:` header parsing → limit/offset + tests
- [ ] `limit`/`offset` query params + tests
- [ ] Precedence between the two, per upstream
      — *accept:* the rule is documented and tested, not guessed
- [ ] `Content-Range` computation (phase 7 consumes it)
      — *accept:* empty, partial, full, and unsatisfiable cases all match the binary

## media_type.py

- [ ] The media-type vocabulary and parsing + tests
      — *accept:* every type upstream knows has a ledger row with a status
- [ ] Negotiation explicitly **not** here — `TODO(phase 4)` comment pointing at
      [`Negotiate.hs`](../../../src/PostgREST/Plan/Negotiate.hs)

## preferences.py

- [ ] `count`, `return`, `resolution`, `handling`, `tx`, `max-affected`, `timezone`
      — *accept:* one test per token, one ledger row per token
- [ ] Multiple tokens in one header, and repeated headers
      — *accept:* both, tested
- [ ] Unknown tokens under `handling=strict` versus `lenient`
      — *accept:* behaviour read from source, not assumed
- [ ] `timezone=` validated against `db_timezones` from the schema cache
      — *accept:* a comment names this as the module's only cache dependency
- [ ] `Preference-Applied` shape recorded for phase 7
      — *accept:* written into [`../response/TODO.md`](../response/TODO.md)

## payload.py

- [ ] JSON object and JSON array of objects + tests
- [ ] Raw bytes kept alongside the parsed value
      — *accept:* a comment cites upstream's PR #1005 rationale
- [ ] CSV, with column order from the header row + tests
- [ ] urlencoded form + tests
- [ ] Differing keys across array elements behaves as upstream's does
      — *accept:* behaviour read from source; a corpus case pins it

## query_params.py — the bulk

- [ ] Error representation decided and implemented **first**: position + expectation
      — *accept:* a comment explains why this precedes the grammar
- [ ] Scanner / token layer + tests
- [ ] Field references, JSON paths (`->`, `->>`, chained) + tests
      — *accept:* the last arrow decides text-vs-json, tested
- [ ] Casts (`::type`) applying to output, not the filter + tests
- [ ] A single filter with each `QuantOperator`, plus `any`/`all` modifiers
- [ ] Each `SimpleOperator`
- [ ] Each `FtsOperator` with its language argument
- [ ] Trilean `is` values
- [ ] `not.` negation
- [ ] Logic trees: `and=`, `or=`, arbitrarily nested + tests
      — *accept:* a 4-deep nesting case in the corpus
- [ ] `order=` with direction and nulls placement
- [ ] `select=` with nesting, aliases, hints, spread, aggregates
      — *accept:* `select=*` stays a wildcard; a comment says resolution is phase 4
- [ ] Percent-decoding at upstream's position, decoded exactly once
      — *accept:* a test proves `%2C` is not treated as a delimiter
- [ ] Unicode identifiers accepted
      — *accept:* a case modelled on
        [`UnicodeSpec.hs`](../../../test/spec/Feature/Query/UnicodeSpec.hs)
- [ ] Hypothesis property: accepted input round-trips through the AST printer
      — *accept:* the property runs in CI and has found at least one case you then
        pinned in the corpus
- [ ] Parse errors match the binary's PGRST code **and message text**
      — *accept:* five hostile inputs compared, all matching

## __init__.py

- [ ] `Action` dispatch from path + method
- [ ] `user_api_request` assembling everything
      — *accept:* schema-blind; a test proves no schema cache is consulted except
        `db_timezones`
- [ ] `user_preferences` called before the body is read, as
      [`App.hs:206`](../../../src/PostgREST/App.hs) does

## Verify

- [ ] `probe run corpus/phase-3/` green
- [ ] `probe run --all` still green for phases 0–2
- [ ] `ruff check` and `mypy --strict pyrest` clean

## Docs

- [ ] `explanation/why-a-hand-written-parser.md` — with `In PostgREST`
- [ ] `explanation/parse-versus-resolve.md` — which errors sit on which side
- [ ] `reference/query-grammar.md` — the real BNF, derived from source
- [ ] `reference/operators.md` — **ledger**, all four families, statuses
- [ ] `reference/prefer-header.md` — **ledger**
- [ ] `reference/select-modifiers.md`
- [ ] `how-to/add-an-operator.md` — written after the third operator, not before
- [ ] `tutorials/parse-a-hostile-query-string.md` — last, clean checkout
- [ ] Upstream commit recorded in [`README.md`](README.md)
