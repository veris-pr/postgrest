# HOWTO — study the query-string DSL

Phase 3. Deliverable: **a written grammar**. It does not exist anywhere else —
not in the docs, not in the code as a grammar — and producing it is what forces
real understanding.

---

## 1. Predict the grammar, before reading

From the user-facing documentation alone, write a grammar for `select=`. Include
embedded resources, aliases, hints, casts, spreads, and aggregates. Then write
one for the filter language including logic trees and negation.

Then predict error codes for ten malformed query strings:

```
?select=)))
?select=a,,b
?id=eq.
?id=notanoperator.1
?or=(a.eq.1
?select=clients(
?order=id.desc.nullsfirst.extra
?select=a::notatype
?limit=-1
?select=count(*),id
```

**Commit before reading.** Your grammar will be wrong in interesting ways, and
comparing it against the real one afterwards is the phase's core exercise.

---

## 2. Read `Types.hs` completely

All 279 lines. This is the vocabulary; everything downstream speaks it. For each
ADT, ask what choice it encodes and what the alternatives would have been.

**Verify:** you can name every constructor of `Operation`, `SelectItem`, and
`LogicTree` unaided.

**Gotcha:** `Action`, `DbAction`, `Resource`, and `Mutation` are four related
types. Draw how they compose before moving on — this is the request taxonomy, and
Phase 4's `ActionPlan` mirrors it.

---

## 3. Take one syntactic form at a time through `QueryParams.hs`

Not linearly. Pick `select=` and follow only its parsing path, ignoring
everything else. Then filters. Then `order`. Then the embed syntax.

**Verify:** for each form, you can state its grammar in BNF-ish notation and
point at the combinator that implements each production.

**Gotcha:** combinator parsers read bottom-up — small parsers combine into larger
ones. Find the *entry point* for each form first, then descend. Starting at the
top of the file and reading down is how this phase takes three weeks.

---

## 4. Probe the parser adversarially

Feed hostile input and predict the outcome first:

- unbalanced parentheses at every nesting depth
- unicode and quoted identifiers
- absurd nesting (50 levels of `and(...)`)
- conflicting `Prefer` values in one header
- duplicate query parameters (`?id=eq.1&id=eq.2`)
- empty values (`?id=eq.`)
- reserved words as column names

**Verify:** ≥8 of 10 predicted error codes correct.

**Gotcha:** some malformed input is *not* rejected here — it parses cleanly and
fails in Phase 4 or in PostgreSQL. Predicting *where* it fails is the sharper
test, and the more useful one.

---

## 5. Read `Preferences.hs` and probe the echo

Six-plus independent dimensions. For each, find what it changes and whether it is
echoed in `Preference-Applied`.

**Verify:** you can predict the `Preference-Applied` header for a request setting
three preferences at once, including one the server ignores.

**Gotcha:** an unsupported or inapplicable preference is silently *not* echoed
rather than rejected. That is the contract — clients detect support by reading
the echo. Confirm this with a probe rather than trusting the sentence.

---

## 6. Read `Payload.hs` and `ApiRequest.hs`

How bodies become `Payload`, and how everything is assembled. Short — 335 lines
together.

**Verify:** you can explain what changes downstream between a single-object body
and an array-of-one body.

---

## 7. Write the grammar

`docs/apirequest/reference/query-grammar.md` — the phase's main artifact and a
genuine contribution candidate. It must be a **scope ledger**: every operator,
modifier, and syntactic form, each marked `understood` / `planned` /
`out-of-scope`, each cited to `QueryParams.hs:line`.

**Verify:** hand it to someone with no PostgREST knowledge; they can construct a
valid three-level embedded query from it alone.

---

## Done when

- You parse `or=(a.eq.1,and(b.eq.2,not.c.is.null))` by hand into the exact
  `LogicTree` the server builds.
- You predict error codes for 10 malformed query strings, ≥8 correct.
- You predict `Preference-Applied` for a three-preference request.
- The written grammar exists, is a scope ledger, and is cited to source.
- You can state which malformed inputs are rejected *here* and which survive to
  Phase 4.

---

## Gotchas

- **Alias vs hint.** `alias:table!hint(col)`. Different syntax, different
  purpose. Getting this wrong makes Phase 4 unreadable.
- **Negation is structural**, not a string prefix.
- **Quantifiers exist.** `QuantAny`/`QuantAll` are easy to skip and change the
  generated SQL.
- **JSON operators chain** and interact with casts. `->`, `->>`, and `::` in one
  expression have a defined order — find it.
- **`limit`/`offset` and the `Range` header overlap.** Both set the same thing.
  Which wins? Predict, then check. That question belongs to Phase 7 but is worth
  noticing now.
- **Do not stop at parsing.** The interesting output is the *typed value*, not
  the fact that parsing succeeded.
