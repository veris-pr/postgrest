# PREREQUISITES — config

The gate before Phase 9.

## Concept self-test

- [ ] You can explain why a server would read configuration from several sources
      and what precedence rules are for. → [`../../READING.md`](../../READING.md)
      *Level 8*
- [ ] You can explain what makes a setting reloadable versus restart-only, in
      general terms — before knowing PostgREST's answer. → *Level 8*
- [ ] You can explain what `ALTER DATABASE … SET` and `ALTER ROLE … SET` store,
      and where. → *Level 1*
- [ ] You can explain a PostgreSQL connection string in both URI and `key=value`
      forms. → *Level 1*
- [ ] You can explain why catalog queries might need to differ across PostgreSQL
      versions. → your own
      [`../../docs/schemacache/explanation/catalog-to-cache.md`](../../docs/schemacache/explanation/catalog-to-cache.md)
- [ ] You can read a large Haskell record and a parser built from applicative
      combinators. → *Level 0*, *Level 3*

## Working prerequisites

- [ ] **Phase 0 green**, with the ability to launch the binary under varying
      configurations.
- [ ] **Phase 2 green.** Version gating closes an open question from that phase.
- [ ] **Phase 8 green.** `Config/JSPath.hs` was studied there; this phase covers
      the rest of the config surface.
- [ ] `psql` access with rights to run `ALTER ROLE … SET`.

## Read first

- [ ] [`README.md`](README.md) — especially the three-sources table.
- [ ] [`test/io/configs/`](../../../test/io/configs/) — skim the corpus before
      reading the parser. Examples first, grammar second, is the right order for
      a format you have never seen.

## Note

This is the phase that makes you useful at *operating* PostgREST rather than
only reasoning about it — precedence surprises and reload semantics are what
actually bite people in production. It is also unusually easy to verify: every
experiment is one `dump-config` away from a definite answer, which makes it a
good phase to move quickly through after the density of phases 5 through 8.
