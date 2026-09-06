# HOWTO — writing reference docs for `observability`

Reference describes what *is*: options, codes, operators, fields. Dry, complete,
and correct.

## Rules

- **Every catalog is a scope ledger.** Every item gets a status:
  `understood` (with a `file.hs:line` citation), `planned(phase N)`, or
  `out-of-scope` with a reason. **No silent gaps.** A table listing 40 operators
  and quietly omitting the 41st reads as complete, and that is the failure mode
  this rule exists to prevent.
- **Cite the source for every table.** Reference derived from documentation
  rather than source is a copy of someone else's possibly-stale summary.
- **Exact strings, byte for byte.** Error messages, header names, GUC names,
  config defaults, SQL fragments. Never paraphrase, never case-normalize.
- **Record the commit** you derived it at, in the footer. Line numbers drift;
  re-sync at phase boundaries only.
- **No narrative.** If you find yourself explaining, that paragraph belongs in
  `../explanation/`.
- **Delegable.** Extraction is mechanical — see
  [`../../../KICKSTART.md`](../../../KICKSTART.md). Verify by spot-checking three
  citations at random; a fabricated citation invalidates the whole run.

## Planned for this module

See the reference rows in [`../README.md`](../README.md).
