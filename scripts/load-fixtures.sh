#!/bin/sh
# Load the PostgREST test fixtures into the `db` service.
#
# Why this exists:
#   Upstream provisions the test DB through Nix (`postgrest-with-pg-<ver> -f
#   test/spec/fixtures/load.sql`, see nix/tools/tests.nix). We don't have Nix
#   in the Docker flow, so this script does the equivalent with plain psql:
#   run `load.sql`, which `\ir`-includes the fixture set in order —
#   database.sql, roles.sql, schema.sql, jwt.sql, jsonschema.sql,
#   privileges.sql, data.sql.
#
# psql variables:
#   - PGUSER  -> roles.sql uses :"PGUSER" (the connecting superuser role).
#   - DBNAME  -> database.sql uses :DBNAME for `ALTER DATABASE :DBNAME ...`.
set -eu

# Run from the fixtures directory so `\ir` relative paths resolve.
cd /test/spec/fixtures

psql \
  -v PGUSER="$PGUSER" \
  -v DBNAME="$PGDATABASE" \
  --set=ON_ERROR_STOP=1 \
  -f load.sql

echo "postgrest-py: fixtures loaded (test schema, projects table, etc.)"