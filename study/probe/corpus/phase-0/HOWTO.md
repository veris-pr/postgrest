# HOWTO — corpus phase 0: Harness

## What belongs here

Baseline cases written in ignorance: a plain read, a filtered read, a one-level embed, a mutation with tx=rollback, an RPC call, a 404, a malformed query string, a bad JWT. These are the beginner's-model baseline and cannot be retaken.

## What does not

- Cases owned by another phase. If a case is really about SQL shape, it belongs
  in `phase-5/` even if you found it while studying something else.
- Recorded behaviour with no prediction. A case file without a prediction is a
  transcription, and its verdict means nothing.
- Anything containing a real secret, credential, or connection string.

## Rules

- **The prediction is written and committed before the case is run.** That commit
  is the timestamp that keeps the exercise honest.
- **Every case records the config it ran under** — in particular `db-pool` and
  `db-prepared-statements`, both of which change what the SQL trace shows.
- **Mutations use `Prefer: tx=rollback`**, or the corpus becomes order-dependent
  and will fail mysteriously weeks later.
- **`confidence` and `notes` are required.** A confident wrong prediction and a
  flagged guess need different follow-up, and the note is what tells you which
  belief to repair.
- **Cases are never deleted.** A case that surprised you once is a regression
  test forever, and it costs nothing.

## Re-running

Every phase boundary, re-run all earlier phases. A case that used to pass and now
diverges means upstream moved — and a diff against code you already understand is
the cheapest learning available.

See [`../../HOWTO.md`](../../HOWTO.md) §4 for the surprise protocol.
