#!/bin/sh
# Differential battery — run a list of request paths against the Python port
# (42000) and the Haskell oracle (42001) and report per-case status/body match.
#
# Usage: scripts/battery.sh
set -u

PY="http://localhost:42000"
HS="http://localhost:42001"

CASES='
/projects
/projects?select=id,name
/projects?select=*
/projects?select=id,name&order=id.desc
/projects?id=eq.1
/projects?id=gt.2
/projects?id=neq.3
/projects?id=in.(1,3,5)
/projects?client_id=is.null
/projects?name=like.Windows*
/projects?order=id.desc
/projects?order=id.desc.nullsfirst
/projects?order=name.asc
/projects?limit=2
/projects?limit=2&offset=1
/projects?and=(id.gt.1,id.lt.4)
/projects?or=(id.eq.1,id.eq.5)
/projects?or=(id.eq.1,client_id.not.is.null)
/projects?select=id&order=id.desc&limit=2
/projects?id=gte.2&id=lte.4&order=id.asc
'

pass=0; fail=0
printf '%s\n' "$CASES" | while IFS= read -r c; do
  [ -z "$c" ] && continue
  pb=$(curl -s -w "|%{http_code}" "$PY$c")
  hb=$(curl -s -w "|%{http_code}" "$HS$c")
  ps="${pb##*|}"; pbody="${pb%|}"
  hs_="${hb##*|}"; hbody="${hb%|}"
  if [ "$pb" = "$hb" ]; then
    echo "MATCH    [$ps] $c"
  else
    echo "MISMATCH (py=$ps hs=$hs_) $c"
    echo "   py: $(printf '%s' "$pbody" | head -c 150)"
    echo "   hs: $(printf '%s' "$hbody" | head -c 150)"
  fi
done