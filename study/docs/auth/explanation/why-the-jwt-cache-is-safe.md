# Why the jwt cache is safe

> **Status: PLANNED** — phase 8. Not yet written.
>
> This file exists so the scaffold's links resolve and so an unwritten document
> is visibly *unwritten* rather than missing. Replace this whole file when you
> write it; do not leave the banner on a finished document.

**Quadrant:** `explanation` · **Module:**
[`modules/auth/`](../../../modules/auth/README.md) · **Phase:** 8

## What this document must do

The invalidation invariant and what breaks without it.

## Required shape

- Drafted from the questions you logged while reading the source.
- Diagram where structure matters — drawn from memory first, then corrected.
- **Ends with an “In PostgREST” section**: exact source links (`file.hs:line`),
  what the module does faithfully, what it special-cases, and **what surprised
  you** — the wrong predictions and the mistaken model behind them.
- Footer records the commit it was written against (`git rev-parse --short HEAD`).

**Not delegable.** A generated explanation is a paraphrase of code you did not
read.

## Produced by

The step in [`modules/auth/HOWTO.md`](../../../modules/auth/HOWTO.md) that names it,
tracked as an item in [`modules/auth/TODO.md`](../../../modules/auth/TODO.md).

## Before writing

Read [`modules/auth/TOREAD.md`](../../../modules/auth/TOREAD.md) for this document's
reading slice, and [`../explanation/HOWTO.md`](HOWTO.md) for the quadrant's
writing rules.
