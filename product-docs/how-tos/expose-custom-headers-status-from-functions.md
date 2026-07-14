# How-to: custom response headers & status from functions

**Task:** let a database function set the HTTP response status and headers.

Assumes [How-to: call database functions](call-database-functions.md).

## The two GUCs

Inside any function PostgREST runs (RPC, or the `db-pre-request` hook),
`set_config(..., true)` (local-to-tx) on two GUCs is read back and applied to
the HTTP response:

| GUC | Value | Effect |
|---|---|---|
| `response.status` | int as text, e.g. `'201'` | replaces the HTTP status |
| `response.headers` | JSON array of `{"Name":"value"}` | extends response headers |

`true` (the third `set_config` arg) means "local to transaction" — exactly
what PostgREST expects.

## Example: return 201 with a custom header

```sql
create function api.create_project(payload json)
returns api.projects as $$
declare
  row api.projects;
begin
  insert into api.projects (name, client_id)
    select name, client_id from json_to_record(payload) as _(name text, client_id int)
    returning * into row;

  perform set_config('response.status', '201', true);
  perform set_config('response.headers',
    '[{"Location":"/projects/'|| row.id ||'"}]', true);

  return row;
end;
$$ language plpgsql volatile;

grant execute on function api.create_project(json) to web_anon;
```

```sh
curl -i -X POST .../rpc/create_project \
  -H "Content-Type: application/json" -d '{"name":"x","client_id":1}'
# HTTP/1.1 201 Created
# Location: /projects/3
```

## Merge rules

- **Status** is *replaced* (the function wins).
- **Headers** are *extended*: a header whose name is already set on the
  response is *not* overwritten by the function's value. The function can
  only add new headers.

## Use it from `db-pre-request`

`PGRST_DB_PRE_REQUEST=api.set_context` runs a function before every request.
Use it to set `request.jwt.claim.*`-style context GUCs, or to set
`response.headers` (e.g. a `Server` or trace header) globally.

## Gotchas

- GUC values are text. `response.status` must be a valid HTTP status integer.
- `response.headers` is a JSON *array of single-key objects*, not one object:
  `[{"A":"1"},{"B":"2"}]`, not `{"A":"1","B":"2"}`.
- Setting these from a plain `SELECT` (not a function) only works if the GUC
  is in the result row's columns the planner exposes — use a function for
  reliability.
- A function returning `void` with `response.status=204` produces an empty
  `204` body.