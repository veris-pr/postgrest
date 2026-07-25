# TOREAD — schemacache (phase 2)

Read in this order, each block immediately before the work it makes concrete.

Curriculum: [`../../READING.md`](../../READING.md) · Gate:
[`PREREQUISITES.md`](PREREQUISITES.md)

---

## Before building the test schema

**Curriculum:** [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
— the PostgreSQL manual on **Foreign Keys** and **Unique Constraints**, and the
`CREATE VIEW` page's updatability section. You are about to build a schema that
exercises every distinction this module must make, so you need to know what the
distinctions are.

**Upstream source:** [`test/spec/fixtures/`](../../../test/spec/fixtures/) — read
upstream's own test schema. It already contains the awkward cases, and modelling
yours on it means your comparisons stay meaningful later.

## Before extracting the catalog queries

**Curriculum:** [level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)
— the manual's **System Catalogs** chapter, specifically `pg_class`,
`pg_namespace`, `pg_attribute`, `pg_constraint`, `pg_proc`, `pg_type`, and
`pg_ts_config`. Do **not** read the whole chapter. Read each catalog's page as
`SchemaCache.hs` queries it, one at a time.

Rogov chapters 1–3 should already be done per the gate. If not, do it now; the
catalog makes much more sense once you know what a relation physically is.

**Project docs:** [`docs/references/schema_cache.rst`](../../../docs/references/schema_cache.rst)
— upstream's own description. Read it *before* the source and check it against the
source afterward; disagreements are doc bugs and candidate contributions
([`../../PLAN.md`](../../PLAN.md) §7).

## Reading the source — order matters

| # | File | Lines | Read for |
|---|---|---|---|
| 1 | [`Identifiers.hs`](../../../src/PostgREST/SchemaCache/Identifiers.hs) | small | the vocabulary everything else uses |
| 2 | [`Table.hs`](../../../src/PostgREST/SchemaCache/Table.hs) | small | the `Table`/`Column` shape you must reproduce |
| 3 | [`Relationship.hs`](../../../src/PostgREST/SchemaCache/Relationship.hs) | small | the cardinality vocabulary — read before the inference that produces it |
| 4 | [`Routine.hs`](../../../src/PostgREST/SchemaCache/Routine.hs) | 147 | params, volatility, return type, media handlers |
| 5 | [`Representations.hs`](../../../src/PostgREST/SchemaCache/Representations.hs) | small | type ↔ media casts |
| 6 | [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) — **the SQL only** | 1,228 | first pass: find and extract every catalog query, ignore all Haskell |
| 7 | [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) — the decoders | | second pass: how rows become the types from 1–5 |
| 8 | [`SchemaCache.hs`](../../../src/PostgREST/SchemaCache.hs) — the loader | | third pass: assembly order and what depends on what |

**The three-pass split on step 6–8 is the method, not a suggestion.** 1,228 lines
read linearly is a slog that teaches little; the same file read as "SQL, then
decoders, then assembly" is three tractable readings that each answer a question.

**Do not follow calls out into `Plan.hs`.** When you see how a relationship is
consumed, note it and come back in phase 4.

## Before writing `relationships.py`

**Curriculum:** re-read your own predictions from
[`HOWTO.md`](HOWTO.md) §0 question 2 before reading upstream's inference. The gap
is the phase's most valuable artifact and it evaporates if you read first.

**Support:** CMU 15-445 lecture on the relational model
([level 2](../../READING.md#level-2--postgres-as-a-system-not-an-interface)) if
cardinality still feels slippery.

## Before writing `routines.py`

**Curriculum:** the PostgreSQL manual on **Function Volatility Categories** and
`pg_proc`. Short, and phase 6 branches on volatility, so getting it right here
prevents a bug that will look like a transaction bug then.

## Before the parity gate

**Upstream source:** [`test/io/test_big_schema.py`](../../../test/io/test_big_schema.py)
— upstream's own large-schema test, which tells you what they consider worth
checking about cache loading. [`test/io/configs/`](../../../test/io/configs/) for
how `db-schemas` and `db-extra-search-path` are exercised.

## Alongside — start now, needed at phase 3

[level 3](../../READING.md#level-3--parsers-and-grammars) — Nystrom, *Crafting
Interpreters* chapters 4–6. Phase 3 is a hand-written parser and it goes much
better if scanning and recursive descent are already familiar. Phase 2 is mostly
SQL reading and leaves room; phase 3 will not.

---

## Prerequisite scaffold docs

Your own, from phase 1. This is the compounding loop: docs you wrote become
required reading, and if they fail to restore your understanding, fixing them is
the first task of this phase.

- [`docs/pipeline/explanation/seven-stages.md`](../../docs/pipeline/README.md) —
  specifically what stage 3 receives, since that is what the cache must present.
- [`docs/pipeline/reference/stages.md`](../../docs/pipeline/README.md) — the ledger.
- [`docs/probe/reference/verdicts.md`](../../docs/probe/README.md) — re-read before
  the parity gate; this is the first phase producing real `PASS`/`DIVERGENT`
  verdicts rather than only `NOT-IMPLEMENTED`.

---

## Docs you will write

Phase 2 is open until all six are off `planned` in
[`../../docs/schemacache/README.md`](../../docs/schemacache/README.md):

| Doc | Quadrant | Must contain |
|---|---|---|
| `what-the-server-must-know.md` | explanation | Why the catalog is cached, what staleness breaks. `In PostgREST` section. |
| `relationship-inference.md` | explanation | **Diagram the cardinality decision.** FKs and uniqueness in, cardinality out. |
| `catalog-queries.md` | reference | **Scope ledger:** every query upstream runs, what it returns, its parameters, port status. |
| `cache-contents.md` | reference | The cache's shape, and the canonical form used for comparison. |
| `run-the-catalog-queries-by-hand.md` | how-to | Extract upstream's SQL and run it in `psql`. Write this *from* §2 of the HOWTO. |
| `read-your-own-schema.md` | tutorial | Two-table schema to a printed cache. Written **last**, tested from a clean checkout. |

Both explanation docs are yours — never delegated
([`../../KICKSTART.md`](../../KICKSTART.md#the-delegation-boundary)). Phase 4 will
require `relationship-inference.md` as prerequisite reading, so write it for a
reader who has forgotten everything: that reader is you.
