# Tutorial: Create, update, delete

**Goal:** perform all four mutation verbs (POST/PUT/PATCH/DELETE) and control
what comes back with the `Prefer` header.

Builds on [Serve your first API](01-serve-your-first-api.md). Examples use
`api.projects(id serial, name text, client_id int)` with the appropriate
`GRANT INSERT/UPDATE/DELETE` on the anonymous role (or an authenticated role —
see [Tutorial: Add JWT auth](05-add-jwt-auth.md)).

## 1. Insert (POST)

`POST /<table>` with a JSON body inserts. The body is a single object or an
array of objects:

```sh
# one row
curl .../projects -H "Content-Type: application/json" \
  -d '{"name":"Windows 10","client_id":1}'

# many rows
curl .../projects -H "Content-Type: application/json" \
  -d '[{"name":"IOS","client_id":2},{"name":"OSX","client_id":2}]'
```

PostgREST feeds the raw JSON to Postgres' `json_to_recordset` and types each
column. The default status is `201 Created`; the body is empty unless you ask
for it (§4).

## 2. Upsert with `ON CONFLICT` (PUT)

`PUT /<table>` is an upsert keyed on the primary key (or columns you name with
`on_conflict`). If the row exists it is updated; if not, inserted:

```sh
curl -X PUT .../projects?id=eq.1 \
  -H "Content-Type: application/json" \
  -H "Prefer: resolution=merge-duplicates" \
  -d '{"id":1,"name":"Windows 7 SP1","client_id":1}'
```

- `Prefer: resolution=merge-duplicates` → `INSERT … ON CONFLICT DO UPDATE`.
- `Prefer: resolution=ignore-duplicates` → `ON CONFLICT DO NOTHING`.
- Omit it and a duplicate PK → `409 Conflict` (`23505`).

Name the conflict target explicitly with `on_conflict`:

```sh
.../projects?id=eq.1&on_conflict=name
```

## 3. Update (PATCH)

`PATCH /<table>?<filters>` with a JSON body updates all matching rows:

```sh
curl -X PATCH '.../projects?id=eq.1' \
  -H "Content-Type: application/json" \
  -d '{"name":"Windows 7 SP1"}'
```

Filters use the same DSL as reads. With no filter, PostgREST refuses
(ambiguous bulk update) unless `Prefer: handling=strict` permits it — be
deliberate.

## 4. Delete (DELETE)

```sh
curl -X DELETE '.../projects?id=eq.999'
```

Filters apply exactly as for reads.

## 5. Control the response with `Prefer`

The `Prefer` header controls the mutation's response body and status:

| `Prefer: return=` | Body | Status |
|---|---|---|
| *(default)* | empty | `204 No Content` |
| `representation` | the affected rows | `200 OK` (or `201` for inserts) |
| `minimal` | empty | `204` |
| `headers-only` | empty + `Content-Range`/`Location` | `200` |

```sh
curl -X PATCH '.../projects?id=eq.1' \
  -H "Prefer: return=representation" \
  -H "Content-Type: application/json" \
  -d '{"name":"renamed"}'
# {"id":1,"name":"renamed","client_id":1}
```

Other `Prefer` directives:

- `count=exact` — fill `Content-Range` total on the mutation's `RETURNING` set.
- `tx=rollback` — run the mutation but roll back (try before you buy).
- `max-affected=N` — reject if more than N rows would change (`409`).
- `handling=strict|lenient` — strict forbids ambiguous operations.

## 6. Restrict which columns are written with `?columns=`

The body may carry extra keys; `?columns=` whitelists what is inserted/updated.
This is the defence against mass-assignment from untrusted clients:

```sh
curl -X PATCH '.../projects?id=eq.1?columns=name' \
  -H "Content-Type: application/json" \
  -d '{"name":"ok","client_id":99}'   # client_id is ignored
```

## What you learned

- POST inserts, PUT upserts (with `resolution`), PATCH updates, DELETE deletes.
- Filters select the rows to mutate (same DSL as reads).
- `Prefer: return=representation` returns the affected rows.
- `on_conflict` names the upsert key; `?columns=` whitelists written columns.
- `tx=rollback` and `max-affected=N` are safety nets.

## Next

- [Tutorial: Embed relationships](04-embed-relationships.md)
- [How-to: upsert with on-conflict](../how-tos/upsert-with-on-conflict.md)
- [Reference: HTTP headers](../reference/http-headers.md) (`Prefer`, `Location`)