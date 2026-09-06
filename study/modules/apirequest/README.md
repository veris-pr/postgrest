# apirequest — the query-string DSL

**Covers:** [`QueryParams.hs`](../../../src/PostgREST/ApiRequest/QueryParams.hs) (864) ·
[`Preferences.hs`](../../../src/PostgREST/ApiRequest/Preferences.hs) (291) ·
[`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) (279) ·
[`ApiRequest.hs`](../../../src/PostgREST/ApiRequest.hs) (197) ·
[`Payload.hs`](../../../src/PostgREST/ApiRequest/Payload.hs) (138) — 1,769 LOC
**Phase:** 3

PostgREST's API surface is a *language*, and this is its parser. Everything a
client can express — projection, filtering, embedding, ordering, aggregation,
conflict resolution — arrives as query-string text and leaves here as a typed
value.

This is rejection point 1: nothing here touches the database or the schema. A
request can be perfectly well-formed and still fail in Phase 4 because no such
table exists. Keeping that boundary crisp is most of what this phase teaches.

---

## Where the vocabulary lives

[`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) is the module to read
first. It is the vocabulary every later phase speaks:

```
  Action ────────── what kind of request is this
    DbAction, Resource, Mutation, InvokeMethod{Inv, InvRead}

  SelectItem ────── what to project, including embeds
    EmbedParam, JoinType, AggregateFunction{Sum,Avg,Max,Min,Count}

  LogicTree ─────── the filter forest          ← recursive; the interesting one
    LogicOperator, Filter, OpExpr, Operation
    OpQuantifier{QuantAny, QuantAll}
    SimpleOperator, QuantOperator, FtsOperator, IsVal

  OrderTerm ─────── ordering
    OrderDirection, OrderNulls

  JsonOperation ─── JSON path traversal
    JsonOperand

  Payload ───────── the request body
```

`LogicTree` ([`Types.hs:196`](../../../src/PostgREST/ApiRequest/Types.hs)) being
recursive is the reason `or=(a.eq.1,and(b.eq.2,not.c.is.null))` works at all, and
the reason precedence is a real concern rather than a formality.

---

## What each file is for

| File | Role | Read it for |
|---|---|---|
| `Types.hs` | the ADTs | The vocabulary. Read first, fully |
| `QueryParams.hs` | the parser — 864 LOC of combinators | The grammar. The bulk of the phase |
| `Preferences.hs` | the `Prefer` header | An underrated surface: count, resolution, representation, handling, tx, max-affected |
| `ApiRequest.hs` | assembles everything from the Wai request | Short; the composition |
| `Payload.hs` | body → `Payload` (JSON, CSV, form) | Where content-type meets parsing |

---

## Key concepts

**Hand-written, not generated.** No grammar file, no parser generator. That is a
deliberate choice with consequences: error messages can be good, and the grammar
lives only in the code — which is exactly why writing it down is this phase's
main deliverable.

**Parsing is separate from resolution.** `?select=clients(name)` parses fine
whether or not `clients` exists. The parser produces structure; the planner
produces meaning. Almost every "why did I get *this* error code" question in
PostgREST is really a question about which of these two stages spoke.

**`Prefer` is a negotiation surface, not a flag.** `Preferences.hs` is 291 lines
because `Prefer` carries at least six independent dimensions, some of which are
echoed back in `Preference-Applied`. Clients depend on that echo.

**Quantifiers are a first-class concept.** `OpQuantifier{QuantAny, QuantAll}`
([`Types.hs:218`](../../../src/PostgREST/ApiRequest/Types.hs)) — operators can be
applied across arrays. Easy to miss on a first read, and it changes the shape of
the generated SQL in Phase 5.

**Full-text search has its own operator family.** `FtsOperator`
([`Types.hs:274`](../../../src/PostgREST/ApiRequest/Types.hs)) plus
`ToTsVector` in [`Plan/Types.hs:27`](../../../src/PostgREST/Plan/Types.hs).
PostgreSQL FTS semantics leak all the way up to the URL, deliberately.

---

## Traps

- **Reading `QueryParams.hs` linearly.** 864 lines of parser combinators is not
  prose. Take one syntactic form at a time — `select`, then filters, then
  `order`, then embeds — and follow only that form's path through the file.
- **Assuming a flat grammar.** `select=` nests arbitrarily; logic trees nest
  arbitrarily; JSON operators chain. Three independent recursions.
- **Confusing an alias with a hint.** `select=alias:table!hint(col)` contains
  both, they look similar, and they do entirely different things. Get this wrong
  and Phase 4's disambiguation logic will be incomprehensible.
- **Ignoring the operator-negation forms.** `not.eq`, `not.in`, `not.like` are
  parsed structurally, not as string prefixes.
- **Treating `Payload.hs` as trivial.** CSV bodies, form bodies, and single-object
  vs array bodies all mean different things downstream, and the difference between
  "one object" and "array of one" is load-bearing for `Prefer: return=`.
- **Assuming URL decoding happens once.** Check where it happens. Double-encoded
  input is a genuine source of upstream issues, and it is worth being precise
  about.

---

## Docs

[`../../docs/apirequest/`](../../docs/apirequest/)
