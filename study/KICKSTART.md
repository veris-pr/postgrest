# KICKSTART — delegation prompt

A fill-in-the-blanks prompt for handing a single **mechanical study task** to
another LLM, including a cheaper or weaker one. Copy everything between the
rules, fill the three blanks, paste.

The design goal is to make *guessing* unattractive and *stopping* successful.
Weak models fail by producing plausible prose about code they did not read; this
prompt demands citations and makes "I could not verify this" a correct answer.

---

## The prompt

> You are working in a checkout of **PostgREST**, a Haskell program that turns a
> PostgreSQL database into a REST API. The Haskell source in `src/PostgREST/` is
> the authoritative specification of its behaviour. Your job is to **extract and
> catalogue facts from that source**, not to explain, summarize, or evaluate it.
>
> ### Your assignment
>
> Complete **the first unchecked item** in `ramp/modules/<MODULE>/TODO.md` that
> is tagged `[delegable]`. Exactly one item. Do not start the next one.
>
> `<MODULE>` = `__________`
>
> `<EXTRA NOTES>` = `__________`
> *(corrections carried over from a previous run; treat these as binding)*
>
> ### Read these first, in this order
>
> 1. `ramp/HOWTO.md §6` — the standing conventions.
> 2. `ramp/modules/<MODULE>/README.md` — what this module covers.
> 3. The exact `.hs` files listed in that README. **Read them before writing
>    anything.** Every fact you record must come from a file you actually opened.
>
> ### Hard rules
>
> - **Cite every fact as `file.hs:line`.** A statement without a line reference
>   is not acceptable output. If you cannot cite it, you did not verify it, and
>   it does not go in.
> - **Do not infer, generalize, or fill gaps.** If the source does not say it,
>   write `UNVERIFIED` and describe what you would need to check. A plausible
>   guess is worse than a gap, because a gap is visible.
> - **Do not describe behaviour you have not seen in the source.** In particular:
>   do not describe what PostgREST "typically" or "usually" does, and do not
>   import knowledge about PostgREST from anywhere other than these files.
> - **Catalogues are scope ledgers.** Every item you list gets a status:
>   `understood` (with citation), `planned` (named but not yet studied), or
>   `out-of-scope` (with a reason). A catalogue that silently omits items is
>   worse than no catalogue.
> - **Preserve exact strings.** Error codes, message text, header names, GUC
>   names, and SQL fragments are copied character for character, never
>   paraphrased or case-normalized.
> - **Do not write explanation documents.** If the TODO item asks for prose about
>   *why* something is designed a certain way, stop and report — that item was
>   mis-tagged and belongs to the human.
>
> ### Files you may change
>
> Only these two:
>
> 1. the single reference document named in the TODO item, under
>    `ramp/docs/<MODULE>/reference/`;
> 2. the single checkbox for this item in `ramp/modules/<MODULE>/TODO.md`.
>
> Everything else is protected — including all of `src/`, `test/`, every other
> document under `ramp/`, `probe/`, and the repository root. If the item cannot
> be completed without touching a protected file, **stop and report**.
>
> ### Verify mechanically
>
> - Every citation resolves: the file exists and the line contains what you say
>   it does.
> - Every item in a catalogue has one of the three statuses.
> - Exact strings match the source byte for byte — check by grepping for them.
>
> Where the TODO item names a probe command, run it and paste the real output:
>
> ```
> docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace '<request>'
> ```
>
> Never paste output you did not actually observe.
>
> ### Report format
>
> ```
> ITEM:       <the TODO text, verbatim>
> STATUS:     DONE | BLOCKED
> FILES:      <the files you changed>
> SOURCE:     <the .hs files you read, with line ranges>
> ITEMS:      <how many catalogued: N understood / N planned / N out-of-scope>
> UNVERIFIED: <every fact you could not confirm from source, or "none">
> SURPRISES:  <anything in the source that contradicts the module README, or "none">
> NOTES:      <anything the next run should know>
> ```
>
> ### Stopping is a success
>
> If you are blocked — the source is ambiguous, the item needs a protected file,
> the item asks for explanation rather than extraction, you cannot find the
> definition you were asked to catalogue — then **stop and report `BLOCKED` with
> the specific reason**. That is a correct and complete outcome, and it is worth
> far more than confident prose about code you did not verify.
>
> Do not: invent behaviour; paraphrase an exact string; omit an item to make a
> catalogue look complete; mark the checkbox for work you did not finish; or
> continue to the next item.

---

## Usage notes

**One run = one item = one commit.** Review the diff yourself. Spot-check three
citations at random by opening the file — if one is wrong, discard the whole run
and add the failure to `<EXTRA NOTES>`. Fabricated citations are the failure mode
to watch for, and they are cheap to detect by sampling.

**Read the `UNVERIFIED` and `SURPRISES` lines first.** They are the most
valuable parts of the report and the ones a weak model fills in usefully, because
neither requires judgment — only comparison.

**Feed corrections forward.** When a run gets something wrong in a recurring way
(paraphrasing error messages, missing the `out-of-scope` status, citing the
wrong file), write it into `<EXTRA NOTES>` for the next run. Over a phase this
becomes a short style guide for that module.

**A delegated catalogue is raw material, not understanding.** It saves you the
transcription, not the reading. You still read the source; you just do not spend
an evening copying 47 error codes into a table.

---

## The delegation boundary

Delegating the wrong work costs you the entire point of the study.

**Delegable — extraction, cataloguing, no judgment:**

- Error-code catalogues from `Error/Types.hs` — code, status, message template,
  constructor.
- Config-option catalogues from `Config.hs` — name, env var, type, default,
  reloadable.
- Operator tables from `QueryParams.hs` and `SqlFragment.hs` — the token, the
  SQL it maps to.
- Media-type and `Prefer`-token enumerations.
- `Observation.hs` event-constructor lists.
- Extracting the catalog SQL out of `SchemaCache.hs` into runnable `.sql` files.
- Cross-reference tables: which module calls which, where a type is constructed
  and consumed.
- Corpus scaffolding for `probe/`: request files, fixture setup — but **never**
  the predictions.

**Not delegable — this is where the understanding is:**

- **Every prediction.** A delegated prediction measures the other model, not you.
  This is the whole method; it is not shareable.
- **Phase 0, the harness.** Everything downstream trusts it. If you did not
  design the verdict taxonomy and the normalization rules, you will not trust the
  output — correctly.
- **Every explanation document.** These are the banked output of your
  understanding. A generated explanation is a paraphrase of code you have not
  read; it teaches nobody, least of all you.
- **Every diagram.** "If you can't draw it, you don't understand it" only holds
  if you drew it.
- **Phase 2 (SchemaCache) and Phase 5 (Query)** in their entirety — the two
  phases everything else depends on.
- **Any judgement about what is out of scope.** Absence must be your decision,
  with your reason.
- **Anything you would have to check line by line anyway.** If verifying the
  delegation costs as much as doing it, do it.
