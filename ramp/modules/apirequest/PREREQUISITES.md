# PREREQUISITES — apirequest (phase 3)

Unaided, before phase 3 opens. Each box points at the
[`../../READING.md`](../../READING.md) level that teaches it.

---

## Working prerequisites

- [ ] **Phase 2 green.** `--dump-schema` matches the binary for upstream's fixture
      database; the catalog-query ledger accounts for every query; both schemacache
      explanation docs are written.
- [ ] `probe run --all` green for phases 0–2.
- [ ] `db_timezones` is in your schema cache — this module needs it for
      `Prefer: timezone=`.

## Parsing — the real gate for this phase

- [ ] You can write a recursive-descent parser for arithmetic expressions with
      precedence, from scratch, without looking anything up.
      → [level 3](../../READING.md#level-3--parsers-and-grammars), Nystrom ch 4–6
- [ ] You can read and write BNF, including recursion and optional elements. → level 3
- [ ] You can explain the difference between a scanner and a parser and why
      separating them helps. → level 3
- [ ] You can explain what backtracking is, what it costs, and why a parser
      combinator library needs an explicit `try`. → level 3, the Parsec paper
- [ ] You can explain why a regex cannot parse arbitrarily nested structures.
      → level 3
- [ ] You can explain what a parse error should contain to be useful: position,
      what was found, what was expected. → level 3

## Property-based testing

- [ ] You can write a Hypothesis strategy generating a recursive structure, and state
      a round-trip property over it. → [level 9](../../READING.md#level-9--testing-culture)
- [ ] You can explain why random input finds parser bugs that examples do not.
      → level 9

## HTTP

- [ ] You can explain percent-encoding, and what changes if a string is decoded
      twice. → [level 6](../../READING.md#level-6--http-as-a-contract)
- [ ] You can explain the `Range` header, `Content-Range`, and status 206 versus 416.
      → level 6
- [ ] You can explain what a `Prefer` header is for, in general, and that a server
      may echo `Preference-Applied`. → level 6, RFC 7240 territory

## PostgREST as a user

You are about to rebuild its request grammar; you should be able to use it fluently
first.

- [ ] You can write, from memory, a request that selects specific columns, filters on
      two conditions with `or`, orders descending with nulls last, and embeds a
      related resource two levels deep.
- [ ] You can explain what `select=*` means and why the server cannot expand it
      without the schema.
- [ ] You have read [`docs/references/api/tables_views.rst`](../../../docs/references/api/)
      and can name five filter operators unaided.

## Reading Haskell

- [ ] You can read a Parsec-style combinator chain — `many`, `sepBy`, `<|>`, `try`,
      `option` — and say what input it accepts.
      → [level 1](../../READING.md#level-1--reading-haskell) + the Parsec paper
- [ ] You can read a large sum type with 20+ constructors and use it as a checklist.
      → level 1

## Concepts specific to this module

- [ ] You can explain why parsing and name-resolution are separate stages here, and
      give one error that belongs on each side — **before** reading upstream's split.
- [ ] You can explain why the four operator families are separate types rather than
      one enum, given that `any`/`all` applies only to one family.
- [ ] You can explain why the raw request body is kept alongside the parsed value.

## Scaffold docs you must have read

- [ ] `docs/pipeline/explanation/seven-stages.md` — this module is stage 2, and its
      output type is the boundary you recorded there.
- [ ] `docs/schemacache/explanation/relationship-inference.md` — not needed to
      *build* this module, but needed to understand why `select=` embedding cannot be
      resolved here.
- [ ] `docs/probe/how-to/add-a-case.md` — this phase adds more corpus cases than any
      before it.

---

## If several boxes are unchecked

The parsing section is the gate, and it is the one place in this project where a few
days of preparation changes the outcome rather than merely the pace: a
hand-rolled string-splitting parser will pass thirty cases and then fail permanently
on nesting, and the rewrite costs more than Nystrom chapters 4–6 ever would.
