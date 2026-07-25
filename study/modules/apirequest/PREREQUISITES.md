# PREREQUISITES — apirequest

The gate before Phase 3.

## Concept self-test

- [ ] You can write a grammar in BNF or EBNF and read someone else's.
      → [`../../READING.md`](../../READING.md) *Level 3*
- [ ] You can explain recursive descent and how precedence is encoded in a
      recursive-descent parser. → *Level 3*
- [ ] You can read parser-combinator code — `many`, `sepBy`, `try`, `<|>` — and
      say what input each accepts. → *Level 3*, and *Level 0* for the operators
- [ ] You can explain the difference between a parse error and a semantic error,
      and give an example of input that is one but not the other. → *Level 3*
- [ ] You can read a recursive ADT (a tree type) and write down an example value
      of it by hand. → *Level 0*
- [ ] You can explain percent-encoding and what double-encoding means.
      → *Level 2*
- [ ] You can explain what a `Prefer` request header is for and why a server
      echoes `Preference-Applied`. → *Level 2*

## Working prerequisites

- [ ] **Phase 0 green.**
- [ ] **Phase 1 green.** You know this module is rejection point 1 and what lies
      on either side of it.
- [ ] **Phase 2 green.** You know what the schema cache holds — necessary to
      classify which malformed inputs are rejected here versus in the planner.

## Read first

- [ ] [`README.md`](README.md) — the vocabulary map, and the alias-vs-hint
      warning.
- [ ] Your own
      [`../../docs/schemacache/reference/relationship-kinds.md`](../../docs/schemacache/reference/relationship-kinds.md)
      — embed syntax names relationships; you need to know what can be named.

## Note on the anchor reading

*Level 3* names *Crafting Interpreters*, which is a book. You do not need all of
it — Part I and the parsing chapters of Part II. If you have written a parser
before, skim to confirm the vocabulary and move on. If you have not, this is the
one place in the study where reading ahead of the code is justified: parsing is
easier learned on a toy language than on 864 lines of production combinators.
