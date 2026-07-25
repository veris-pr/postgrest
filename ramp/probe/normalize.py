"""Pure functions that strip legitimate difference from a response before
comparison: the Date header, Server-Timing values, connection ids, JSON
key order. Normalization bugs masquerade as parity bugs, so every function
here is unit-tested.

Ports:  -
Phase:  0
Status: NOT IMPLEMENTED

Design:     ramp/probe/README.md
Work order: ramp/probe/HOWTO.md
"""
