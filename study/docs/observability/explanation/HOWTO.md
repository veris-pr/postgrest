# HOWTO — writing explanation docs for `observability`

Explanation is *why*. This is where your understanding gets banked, and it is the
quadrant that makes the whole study worth doing.

## Rules

- **Drafted from your own questions.** While reading, you kept a list of things
  you could not answer. Those questions are the outline.
- **Diagrams where structure matters.** If you cannot draw it, you have not
  understood it. Draw from memory first, then correct against the source — the
  corrections are the learning. ASCII or Mermaid, either is fine.
- **Every explanation doc ends with an "In PostgREST" section**, containing:
  - links to the exact source (`file.hs:line`);
  - what the module does faithfully to its stated design;
  - what it special-cases, and why;
  - **what surprised you** — your wrong predictions and the mistaken model behind
    them. This section is the most re-read part of any document here.
- **Record the commit** in the footer. Re-sync at phase boundaries only.
- **Never delegable.** A generated explanation is a paraphrase of code you did
  not read. It teaches nobody, least of all you.

## Planned for this module

See the explanation rows in [`../README.md`](../README.md).
