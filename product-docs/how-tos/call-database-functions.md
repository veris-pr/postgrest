# How-to: call database functions (RPC)

**Task:** expose and call PostgreSQL functions (`/rpc/<name>`).

Assumes [Tutorial: Serve your first API](../tutorials/01-serve-your-first-api.md).

## Define the function

```sql
create function api.get_projects(min_id int)
returns setof api.projects
language sql stable as $$
  select * from api.projects where id >= min_id order by id;
$$;

grant execute on function api.get_projects(int) to web_anon;
```

PostgREST introspects the function's parameters and return shape from
`pg_catalog` and exposes it at `/rpc/get_projects`.

## Call it

Args come from the query string (GET) or the JSON body (POST):

```sh
# GET, args in query string
curl '.../rpc/get_projects?min_id=2'

# POST, args in body
curl -X POST .../rpc/get_projects \
  -H "Content-Type: application/json" \
  -d '{"min_id":2}'
```

The response shape follows the return kind:

| Returns | Body |
|---|---|
| scalar single | bare value `42` |
| scalar setof | array of scalars `[1,2,3]` |
| composite single | one object `{"id":1,...}` |
| composite setof | array of objects `[{"id":1},...]` |
| `void` | empty, status `204` |

## Apply read DSL to the result

If the function returns `setof <table>` or a composite type, the result is
treated like a table — `select`, filters, `order`, `limit`, embeds all apply:

```sh
curl '.../rpc/get_projects?min_id=1&select=id,name&order=id.desc&limit=2'
```

## Filter and paginate RPC results

```sh
'.../rpc/get_projects?min_id=1&id=lt.5'
'.../rpc/get_projects?min_id=1&order=id.asc&limit=10'
```

## Embed from RPC

```sh
'.../rpc/get_projects?min_id=1&select=id,name,clients(name)'
```

## `Prefer: return=` for RPC

Same as mutations:

```sh
?select=id,name           # default — return result rows
?limit=0                  # empty body, just headers
```

## A function that overrides the HTTP response

Set the `response.status` / `response.headers` GUCs inside the function:

```sql
create function api.create_thing(...)
returns ... as $$
  perform set_config('response.status','201',true);
  perform set_config('response.headers',
    '[{"Content-Type":"application/json"}]', true);
  insert ... returning ...;
$$;
```

PostgREST reads these GUCs from the result row and applies them to the HTTP
response (status replaced; headers extended, existing names preserved). See
[How-to: custom headers/status from functions](expose-custom-headers-status-from-functions.md).

## Gotchas

- Unknown function → `PGRST202` / 404 (with a "did you mean" hint).
- Arg type casts to the parameter's Postgres type; missing args → `NULL`.
- Function-level settings (`work_mem`, etc.) can be hoisted via
  `PGRST_DB_HOISTED_TX_SETTINGS`.