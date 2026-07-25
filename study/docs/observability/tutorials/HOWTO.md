# HOWTO — writing tutorials for `observability`

A tutorial takes someone who knows nothing through **one concrete artifact**,
start to finish, and leaves them with something that works.

## Rules

- **Write these last.** A tutorial encodes a stable understanding. Written while
  the module is still surprising you, it will teach your misconceptions.
- **One artifact, one path.** No branching, no "you could also". A tutorial that
  offers choices is a how-to guide wearing the wrong hat.
- **Every command runs.** Test the whole thing from a clean checkout before
  committing. A tutorial with one broken step is worse than none — the reader
  cannot tell whether they or the document is wrong.
- **State the ending up front.** "By the end you will have traced a request from
  URL to SQL and back." The reader should know what they are buying.
- **No explanation.** Link to `../explanation/` instead. The moment a tutorial
  starts justifying itself it stops being followable.

## Status

No tutorials are planned for this module during the study phases. That is
deliberate, not an oversight: tutorials are the last quadrant to write, and only
where a genuine end-to-end path is worth teaching someone else.

If you write one, add it to [`../README.md`](../README.md).
