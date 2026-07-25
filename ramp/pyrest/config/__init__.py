"""AppConfig: three sources (environment, .conf file, in-database) with a
precedence rule, and the reloadable versus restart-only split. 805 LOC
upstream.

Ports:  src/PostgREST/Config.hs
Phase:  9
Status: NOT IMPLEMENTED

Work order and verification: ramp/modules/config/HOWTO.md
Concepts and parity traps:   ramp/modules/config/README.md
"""
