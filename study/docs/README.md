# docs — the output

This is what the study produces. Not notes: documentation, structured by
[Diátaxis](https://diataxis.fr), one tree per module.

A phase is not done until its documents are written. That rule is the one that
decays first and matters most — an undocumented phase leaves nothing behind but
a feeling of having read something.

---

## The four quadrants

| Quadrant | Answers | Written | Delegable |
|---|---|---|---|
| `tutorials/` | "Take me through it" | Last, after the module stops surprising you | No |
| `how-to/` | "I have a goal" | When you have re-derived a procedure twice | Partly |
| `reference/` | "What is it exactly" | In the same commit as the understanding | **Yes** |
| `explanation/` | "Why is it like this" | From the questions you logged while reading | **Never** |

Each quadrant folder carries its own `HOWTO.md` with the rules for that kind of
writing.

---

## Two house rules

**1. Every explanation doc ends with an "In PostgREST" section.** Links to the
exact source (`file.hs:line`), what the module does faithfully to its stated
design, what it special-cases, and — the part you will re-read most — **what
surprised you**, including the mistaken model behind each wrong prediction.

**2. Catalog-style references are scope ledgers.** Every item marked
`understood` (with a citation), `planned(phase N)`, or `out-of-scope` with a
reason. A table listing 40 operators and quietly omitting the 41st reads as
complete. No silent gaps.

---

## Trees

| Phase | Tree | Module |
|---|---|---|
| 0 | [`probe/`](probe/) | [`../probe/`](../probe/) |
| 1 | [`pipeline/`](pipeline/) | [`../modules/pipeline/`](../modules/pipeline/) |
| 2 | [`schemacache/`](schemacache/) | [`../modules/schemacache/`](../modules/schemacache/) |
| 3 | [`apirequest/`](apirequest/) | [`../modules/apirequest/`](../modules/apirequest/) |
| 4 | [`plan/`](plan/) | [`../modules/plan/`](../modules/plan/) |
| 5 | [`query/`](query/) | [`../modules/query/`](../modules/query/) |
| 6 | [`maintx/`](maintx/) | [`../modules/maintx/`](../modules/maintx/) |
| 7 | [`response/`](response/) | [`../modules/response/`](../modules/response/) |
| 7 | [`error/`](error/) | [`../modules/error/`](../modules/error/) |
| 8 | [`auth/`](auth/) | [`../modules/auth/`](../modules/auth/) |
| 9 | [`config/`](config/) | [`../modules/config/`](../modules/config/) |
| 10 | [`runtime/`](runtime/) | [`../modules/runtime/`](../modules/runtime/) |
| 11 | [`observability/`](observability/) | [`../modules/observability/`](../modules/observability/) |

---

## The compounding loop

These documents are not only output — they are the **curriculum for later
phases**. Each module's `TOREAD.md` lists earlier documents as required reading:

```
  schemacache/relationship-kinds.md ──▶ plan/the-embedding-tree.md
                                          │
  apirequest/query-grammar.md ────────────┤
                                          ▼
                                   query/how-embedding-becomes-sql.md
  maintx/how-rls-sees-the-jwt.md ──▶ auth/jwt-to-role.md
```

A thin document in Phase 2 shows up as an inability to predict in Phase 5. That
is the mechanism that makes writing them honestly worth it — and it is also the
best early-warning system in the study.

---

## Not upstream documentation

These live here, not in [`../../docs/`](../../docs/) or
[`../../product-docs/`](../../product-docs/), which belong to the PostgREST
project. Some of what you write here may be worth contributing upstream —
`error/pgrst-codes.md`, `apirequest/query-grammar.md`, and
`config/options.md` are the usual candidates — but that is a deliberate,
separate act. See [`../PLAN.md`](../PLAN.md) §7.
