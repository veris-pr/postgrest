# Request gucs

> **Status: PLANNED** — phase 6. Not yet written.
>
> This file exists so the scaffold's links resolve and so an unwritten document
> is visibly *unwritten* rather than missing. Replace this whole file when you
> write it; do not leave the banner on a finished document.

**Quadrant:** `reference` · **Module:**
[`modules/maintx/`](../../../modules/maintx/README.md) · **Phase:** 6

## What this document must do

Scope ledger: every GUC set, in order, with what reads it.

## Required shape

- **Scope ledger.** Every item marked `understood` (with a `file.hs:line`
  citation), `planned(phase N)`, or `out-of-scope` with a reason. No silent gaps.
- Exact strings copied byte for byte — never paraphrased, never case-normalized.
- Every table cites the source file it was derived from.
- Footer records the commit it was derived at.

Extraction is **delegable** — see [`KICKSTART.md`](../../../KICKSTART.md). Verify
by spot-checking three citations at random.

## Produced by

The step in [`modules/maintx/HOWTO.md`](../../../modules/maintx/HOWTO.md) that names it,
tracked as an item in [`modules/maintx/TODO.md`](../../../modules/maintx/TODO.md).

## Before writing

Read [`modules/maintx/TOREAD.md`](../../../modules/maintx/TOREAD.md) for this document's
reading slice, and [`../reference/HOWTO.md`](HOWTO.md) for the quadrant's
writing rules.
