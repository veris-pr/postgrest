# Normalization rules

> **Status: PLANNED** — phase 0. Not yet written.
>
> This file exists so the scaffold's links resolve and so an unwritten document
> is visibly *unwritten* rather than missing. Replace this whole file when you
> write it; do not leave the banner on a finished document.

**Quadrant:** `reference` · **Module:**
[`probe/`](../../../probe/README.md) · **Phase:** 0

## What this document must do

Scope ledger: every normalization rule and why that field is volatile.

## Required shape

- **Scope ledger.** Every item marked `understood` (with a `file.hs:line`
  citation), `planned(phase N)`, or `out-of-scope` with a reason. No silent gaps.
- Exact strings copied byte for byte — never paraphrased, never case-normalized.
- Every table cites the source file it was derived from.
- Footer records the commit it was derived at.

Extraction is **delegable** — see [`KICKSTART.md`](../../../KICKSTART.md). Verify
by spot-checking three citations at random.

## Produced by

The step in [`probe/HOWTO.md`](../../../probe/HOWTO.md) that names it,
tracked as an item in [`probe/TODO.md`](../../../probe/TODO.md).

## Before writing

Read [`probe/TOREAD.md`](../../../probe/TOREAD.md) for this document's
reading slice, and [`../reference/HOWTO.md`](HOWTO.md) for the quadrant's
writing rules.
