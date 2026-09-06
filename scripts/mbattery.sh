#!/bin/sh
# Mutation differential battery — POST/PATCH/PUT/DELETE against py (42000) and
# the Haskell oracle (42001). All requests use `Prefer: tx=rollback` (honoured
# via db-tx-end=commit-allow-override) so neither side persists changes and the
# two can be compared cleanly.
#
# Usage: scripts/mbattery.sh
set -u

PY="http://localhost:42000"
HS="http://localhost:42001"
RB="Prefer: tx=rollback"
JSON="Content-Type: application/json"

cmp_case() {  # label method path prefer body
  label="$1"; method="$2"; path="$3"; prefer="$4"; body="$5"
  prefhdr="$RB"
  [ -n "$prefer" ] && prefhdr="$RB, $prefer"
  if [ "$method" = "DELETE" ]; then
    pb=$(curl -s -w "|%{http_code}" -X DELETE -H "$prefhdr" "$PY$path")
    hb=$(curl -s -w "|%{http_code}" -X DELETE -H "$prefhdr" "$HS$path")
  elif [ "$method" = "PATCH" ]; then
    pb=$(curl -s -w "|%{http_code}" -X PATCH -H "$prefhdr" -H "$JSON" -d "$body" "$PY$path")
    hb=$(curl -s -w "|%{http_code}" -X PATCH -H "$prefhdr" -H "$JSON" -d "$body" "$HS$path")
  elif [ "$method" = "PUT" ]; then
    pb=$(curl -s -w "|%{http_code}" -X PUT -H "$prefhdr" -H "$JSON" -d "$body" "$PY$path")
    hb=$(curl -s -w "|%{http_code}" -X PUT -H "$prefhdr" -H "$JSON" -d "$body" "$HS$path")
  else
    pb=$(curl -s -w "|%{http_code}" -X POST -H "$prefhdr" -H "$JSON" -d "$body" "$PY$path")
    hb=$(curl -s -w "|%{http_code}" -X POST -H "$prefhdr" -H "$JSON" -d "$body" "$HS$path")
  fi
  ps="${pb##*|}"; hs_="${hb##*|}"
  if [ "$pb" = "$hb" ]; then
    echo "MATCH    [$ps] $label"
  else
    echo "MISMATCH (py=$ps hs=$hs_) $label"
    echo "   py: ${pb%|}" | head -c 200
    echo "   hs: ${hb%|}" | head -c 200
  fi
}

cmp_case "POST representation"    POST   /projects "return=representation" '{"id":99,"name":"TestProj","client_id":1}'
cmp_case "POST minimal"           POST   /projects "return=minimal"        '{"id":99,"name":"TestProj","client_id":1}'
cmp_case "PATCH update id=1"      PATCH  "/projects?id=eq.1" ""             '{"name":"Patched"}'
cmp_case "PATCH minimal id=1"      PATCH  "/projects?id=eq.1" "return=minimal" '{"name":"Patched2"}'
cmp_case "DELETE id=1"             DELETE "/projects?id=eq.1" ""            ""
cmp_case "DELETE minimal id=2"     DELETE "/projects?id=eq.2" "return=minimal" ""
cmp_case "POST duplicate id=1"     POST   /projects ""                     '{"id":1,"name":"Dup","client_id":1}'
cmp_case "POST FK invalid"         POST   /projects ""                     '{"id":98,"name":"BadFK","client_id":99999}'
cmp_case "PUT upsert id=1"         PUT    "/projects?id=eq.1" ""           '{"id":1,"name":"Upserted","client_id":1}'
cmp_case "POST array"              POST   /projects ""                     '[{"id":96,"name":"A","client_id":1},{"id":97,"name":"B","client_id":1}]'