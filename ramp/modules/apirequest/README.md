# apirequest

**Ports:** [`ApiRequest.hs`](../../../src/PostgREST/ApiRequest.hs) (197) ·
[`QueryParams.hs`](../../../src/PostgREST/ApiRequest/QueryParams.hs) (**864**) ·
[`Preferences.hs`](../../../src/PostgREST/ApiRequest/Preferences.hs) (291) ·
[`Payload.hs`](../../../src/PostgREST/ApiRequest/Payload.hs) (138) ·
[`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs) (279) ·
[`RangeQuery.hs`](../../../src/PostgREST/RangeQuery.hs) (121) ·
[`MediaType.hs`](../../../src/PostgREST/MediaType.hs) (209)
**Phase:** 3 · **Upstream commit:** _(fill in when the phase opens)_

Docs: [`../../docs/apirequest/README.md`](../../docs/apirequest/README.md)

---

## What this module is

Stage 2 of the pipeline: an HTTP request becomes an `ApiRequest`, **without
consulting the schema cache**. This module knows the *grammar* of a PostgREST
request; it does not know whether `items` is a table or whether `id` is a column.

That separation is the module's defining property and the thing most worth
understanding here.

```
   method + path + query string + headers + body
                      │
        ┌─────────────┼─────────────┬──────────────┐
        ▼             ▼             ▼              ▼
     Action      QueryParams   Preferences      Payload
   (from path   (the DSL:      (Prefer:       (JSON/CSV/
    + method)    select,        count,          form →
                 filters,       return,         columns +
                 order,         resolution,     rows)
                 logic trees)   handling…)
        └─────────────┴─────────────┴──────────────┘
                      ▼
                  ApiRequest        ← no schema knowledge in it
```

## Planned files

| File | Ports | Notes |
|---|---|---|
| [`types.py`](../../pyrest/apirequest/types.py) | `Types.hs` | **Build first.** The vocabulary everything else produces |
| [`media_type.py`](../../pyrest/apirequest/media_type.py) | `MediaType.hs` | The media-type enum and parsing. Negotiation itself is phase 4 |
| [`range_query.py`](../../pyrest/apirequest/range_query.py) | `RangeQuery.hs` | Pure, 121 lines, ideal warm-up |
| [`preferences.py`](../../pyrest/apirequest/preferences.py) | `Preferences.hs` | Every `Prefer:` token |
| [`payload.py`](../../pyrest/apirequest/payload.py) | `Payload.hs` | JSON object/array, CSV, urlencoded |
| [`query_params.py`](../../pyrest/apirequest/query_params.py) | `QueryParams.hs` | **The parser.** The bulk of the phase |
| [`__init__.py`](../../pyrest/apirequest/__init__.py) | `ApiRequest.hs` | Assembly + `Action` dispatch. Last |

## Key concepts to carry over

**It is a real grammar, parsed with parser combinators.** Upstream imports
`Text.ParserCombinators.Parsec` ([`QueryParams.hs:23`](../../../src/PostgREST/ApiRequest/QueryParams.hs)).
`select=id,author(name,books(title))` is nested, `and=(a.eq.1,or=(b.eq.2,c.eq.3))`
is recursive, and `select=data->>x::text` has three levels of operator. A pile of
`split(",")` calls cannot parse this correctly, and every attempt fails on the same
inputs.

**Parse errors here are `PGRST100`-family, and they are specific.** Upstream reports
the parse position and expectation, using Parsec's error machinery
(`errorMessages` is imported for exactly this). Matching the message text is part
of parity.

**Operators come in four families**, and the split is structural, not cosmetic
([`Types.hs`](../../../src/PostgREST/ApiRequest/Types.hs)):

| Family | Members | Property |
|---|---|---|
| `QuantOperator` | `eq gte gt lte lt like ilike match imatch` (9) | can take `any`/`all` modifiers |
| `SimpleOperator` | `neq cs cd ov sl sr nxr nxl adj` (9) | cannot |
| `FtsOperator` | `fts plfts phfts wfts` (4) | take a language argument |
| trilean `is` | `null not_null true false unknown` | a distinct value space |

Port the families as separate types. Flattening them into one enum loses the
`any`/`all` constraint and produces accepted-but-invalid requests.

**`Action` is not the HTTP method.** It is
`ActDb DbAction | ActRelationInfo | ActRoutineInfo | ActSchemaInfo` — so `OPTIONS`
and the root endpoint are different actions, not special-cased methods.

**Preferences are read before the body.** `userPreferences` is called at
[`App.hs:206`](../../../src/PostgREST/App.hs), before `strictRequestBody` at 208,
and it needs `dbTimezones` from the schema cache for `Prefer: timezone=`. That is
the one place this module touches the cache, and it is worth noticing.

**The body is read strictly and cached raw.** `Payload.hs` keeps the raw
`ByteString` rather than a parsed value, with a comment citing PR #1005: large
payloads made re-encoding expensive. Keep the raw bytes.

## Parity traps

- **Percent-decoding order.** Decode once, at the right point. Decoding twice makes
  `%2C` become a delimiter — a genuine injection-adjacent bug.
- **Empty versus absent.** `?select=` and no `select` at all differ. So do
  `?id=eq.` and `?id=eq.null`.
- **`select=*` is not "all columns" at parse time** — it stays a wildcard until
  phase 4 resolves it, because resolving needs the schema.
- **Casts apply to output, not to the filter.** `select=id::text` casts the returned
  column; `id=eq.1` still compares as the column's type.
- **JSON operators `->` and `->>` differ in return type** and chain
  (`data->a->>b`). The last arrow decides text-versus-json.
- **Ranges have two sources.** `Range:` header *and* `limit`/`offset` params.
  Precedence is defined; read it rather than guessing, and note that
  `RangeQuery.hs` also computes the response `Content-Range` consumed in phase 7.
- **`Prefer` accepts multiple tokens in one header and repeated headers.** Both.
- **CSV needs the header row to determine columns**, and column order comes from it.
- **Unicode in identifiers is legal.** `test/spec/Feature/Query/UnicodeSpec.hs`
  exists; your parser must not assume ASCII.

## Deliberately deferred

| Thing | To |
|---|---|
| Resolving names against the schema | phase 4 — this module stays schema-blind |
| Content negotiation (`Negotiate.hs`) | phase 4 |
| Turning the AST into SQL | phase 5 |
| `Content-Range` on responses | phase 7, using this module's computation |
