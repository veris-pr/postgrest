# How-to: upsert with `ON CONFLICT`

**Task:** insert-or-update (upsert) and insert-or-ignore.

Assumes [Tutorial: Create, update, delete](../tutorials/03-create-update-delete.md).

## Insert-or-update (merge)

`PUT /<table>` with `Prefer: resolution=merge-duplicates` emits
`INSERT … ON CONFLICT (<key>) DO UPDATE`:

```sh
curl -X PUT .../projects?id=eq.1 \
  -H "Content-Type: application/json" \
  -H "Prefer: resolution=merge-duplicates" \
  -d '{"id":1,"name":"Windows 7 SP1","client_id":1}'
```

By default the conflict target is the primary key. Name it explicitly with
`on_conflict`:

```sh
?on_conflict=name
```

## Insert-or-ignore

`Prefer: resolution=ignore-duplicates` → `ON CONFLICT DO NOTHING`:

```sh
curl -X POST .../projects \
  -H "Prefer: resolution=ignore-duplicates" \
  -H "Content-Type: application/json" \
  -d '[{"id":1,"name":"dup"}, {"id":99,"name":"new"}]'
# id=1 ignored, id=99 inserted → 201
```

## Default behaviour (no resolution)

Without a `resolution` preference, a duplicate conflict surfaces as
`409 Conflict` with code `23505` (unique violation) or `23503` (FK violation).

## Combine with `return=representation`

```sh
curl -X PUT .../projects?id=eq.1 \
  -H "Prefer: resolution=merge-duplicates, return=representation" \
  -H "Content-Type: application/json" \
  -d '{"id":1,"name":"renamed"}'
# {"id":1,"name":"renamed","client_id":1}
```

Multiple `Prefer` directives are comma-separated.

## Mass-assign safe upserts

Pair with `?columns=` to whitelist written columns even when the body carries
extra keys:

```sh
curl -X PUT '.../projects?id=eq.1?columns=name,client_id' \
  -H "Prefer: resolution=merge-duplicates, return=representation" \
  -d '{"id":1,"name":"x","client_id":2,"evil":"ignored"}'
```

## Gotchas

- `resolution` only applies to `PUT` (and `POST` with a conflict target).
- The conflict target must be a unique constraint/PK; a non-unique column →
  Postgres error, not an upsert.
- `merge-duplicates` updates *all* non-key columns from the body.