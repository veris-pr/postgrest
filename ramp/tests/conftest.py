"""Shared fixtures for the pyrest unit suite.

Upstream's black-box suite in test/io/ is the acceptance gate and runs
unchanged against the port -- see ramp/probe/README.md. This suite covers the
unit-level checks that upstream keeps in Haskell under test/spec/, ported as
behavioural intent only, never as tests of upstream's internals.
"""
