#!/bin/sh
# Differential probe: hit the same endpoint on the Python port (42000) and the
# Haskell oracle (42001) and diff HTTP status, selected headers, and body.
#
# This is the incremental validation gate (PORTING_PLAN.md §6, item 0): for
# each behaviour we port, we compare the Python port against the Haskell
# reference binary on the same DB + config. Matching responses = parity.
#
# Usage:   scripts/diff.sh /projects
#          scripts/diff.sh "/projects?select=id,name&order=id.desc"
set -eu

PATH_ARG="${1:-/projects}"
PY_URL="http://localhost:42000"
HS_URL="http://localhost:42001"

probe() {  # label url
  label="$1"; url="$2"
  echo "=== $label  $url$PATH_ARG ==="
  # Capture status line + a few content-negotiation/range headers, body to file.
  curl -sS -D - "$url$PATH_ARG" -o "/tmp/diff.$label.body" \
    | sed -n '1p; /^Content-Type:/Ip; /^Content-Range:/Ip; /^Content-Location:/Ip; /^Content-Length:/Ip; /^Vary:/Ip' \
    > "/tmp/diff.$label.hdr"
  cat "/tmp/diff.$label.hdr"
  echo "--- body (first 400 bytes) ---"
  head -c 400 "/tmp/diff.$label.body"; echo
  echo
}

probe py "$PY_URL"
probe hs "$HS_URL"

echo "=== DIFF headers (py vs hs) ==="
if diff -u "/tmp/diff.py.hdr" "/tmp/diff.hs.hdr"; then echo "HEADERS_MATCH"; fi

echo "=== DIFF body (py vs hs) ==="
if diff -u "/tmp/diff.py.body" "/tmp/diff.hs.body"; then echo "BODY_MATCH"; fi