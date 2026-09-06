# How-to: control output with `Prefer`

**Task:** use the `Prefer` header to drive count, return shape, resolution,
handling, transactions, and max-affected.

Assumes [Tutorial: Create, update, delete](../tutorials/03-create-update-delete.md).

`Prefer` is a comma-separated list of directives. The response echoes applied
directives in `Preference-Applied`.

## `return=` — what the body contains

| `return=` | Body | Status (mutate) |
|---|---|---|
| *(omitted)* / `minimal` | empty | `204` |
| `representation` | affected rows | `200` (or `201` insert) |
| `headers-only` | empty + `Content-Range`/`Location` | `200` |

```sh
-H "Prefer: return=representation"
```

## `count=` — materialise the total

```sh
-H "Prefer: count=exact"          # accurate (scans)
-H "Prefer: count=planned"        # planner estimate
-H "Prefer: count=estimated"      # estimate → exact refinement
```

→ `Content-Range: 0-N/<total>`, `Preference-Applied: count=<mode>`.

## `resolution=` — upsert behaviour

```sh
-H "Prefer: resolution=merge-duplicates"    # ON CONFLICT DO UPDATE
-H "Prefer: resolution=ignore-duplicates"  # ON CONFLICT DO NOTHING
```

See [How-to: upsert](upsert-with-on-conflict.md).

## `handling=` — ambiguity guard

```sh
-H "Prefer: handling=strict"     # refuse ambiguous bulk ops (default-ish)
-H "Prefer: handling=lenient"    # allow
```

`strict` rejects e.g. `PATCH`/`DELETE` with no filter (would hit every row).

## `tx=` — transaction control

```sh
-H "Prefer: tx=rollback"         # run but roll back (dry-run)
-H "Prefer: tx=commit"           # default
```

Requires `PGRST_DB_TX_END=commit-allow-override`.

## `max-affected=N` — bound the blast radius

```sh
-H "Prefer: max-affected=1"      # reject if >1 row would change → 409
```

## Combine

```sh
-H "Prefer: return=representation, count=exact, resolution=merge-duplicates"
```

## Gotchas

- Unknown directives are ignored (no error).
- `tx=rollback` still returns the would-be body if `return=representation`.
- `Preference-Applied` reflects what PostgREST actually did, which may differ
  from the request if a directive was incompatible.