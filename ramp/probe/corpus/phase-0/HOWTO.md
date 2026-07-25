# Corpus — phase 0: Harness

**What belongs here.** Cases that prove the harness itself works: a deliberately wrong expectation
(must report DIVERGENT), an unbuilt endpoint (must report NOT-IMPLEMENTED),
a normalization edge case.

**What does not.** Cases belonging to a later phase. A case that needs
behaviour you have not built yet reports `NOT-IMPLEMENTED`, which is honest
but useless as a signal — park it in the later phase's directory, where it
gets picked up when that phase opens.

**Adding a case.** Write the request first and your *prediction* of the
response second, before running anything:

```bash
probe run ramp/probe/corpus/phase-0/<case>.yaml
```

A prediction you got wrong is the point of the exercise. Record what you
believed in the case file's `predicted:` field and the source file and line
that proves otherwise in `learned:`.

**Never hand-write an expectation.** Expected output comes from an oracle:

```bash
probe record ramp/probe/corpus/phase-0/<case>.yaml
```

Hand-written expectations encode what you assume, and catching exactly that
is what the harness is for.

Case file format: [../../README.md](../../README.md).
Ledger of cases derived from upstream's suites: [../MANIFEST.md](../MANIFEST.md).
