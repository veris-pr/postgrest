# Tutorial: Serve your first API

**Goal:** take an empty PostgreSQL database to a live read/write REST API in a
few minutes, and understand what just happened.

This is a *learning* tutorial — it shows one path, explains each step, and
holds your hand. For the exhaustive options see
[Configuration reference](../reference/configuration.md).

## 0. What you need

- A Postgres database you can connect to (local, Docker, or hosted).
- The `postgrest` binary on your `PATH` (or a container image).

If you want to follow along with Docker, the
[dev environment](../../DEVELOPMENT.md#5-development-environment) ships a
`postgres:16` + PostgREST pair. The examples below use `localhost:3000`.

## 1. Create the schema

PostgREST does not create your schema — you do. Connect to Postgres and run:

```sql
-- a role PostgREST will use for unauthenticated ("anonymous") requests
create role web_anon login noinherit;
-- the schema you expose; call it whatever you like
create schema api;

create table api.projects (
  id  serial primary key,
  name text not null,
  client_id int
);

-- let the anonymous role read the table
grant select on api.projects to web_anon;
```

That last `grant` is the whole access-control story for reads: PostgREST
impersonates a Postgres role per request and lets Postgres enforce
permissions. No separate auth layer.

## 2. Start the server

Point PostgREST at the database and tell it which schema to expose and which
role anonymous requests use:

```sh
postgrest \
  -e "PGRST_DB_URI=postgres://postgres:postgres@localhost/postgres" \
  -e "PGRST_DB_SCHEMAS=api" \
  -e "PGRST_DB_ANON_ROLE=web_anon"
```

(Equivalent: set `PGRST_DB_URI`, `PGRST_DB_SCHEMAS`, `PGRST_DB_ANON_ROLE` as
environment variables, or write them to a `.conf` file.)

You should see a startup banner and a "listening on" line. The server is now
serving the `api` schema as a REST API on port 3000.

## 3. Make your first request

```sh
curl http://localhost:3000/projects
```

You get an empty JSON array — `[]` — because the table is empty. That is a
real answer: PostgREST parsed the path, resolved `projects` against the schema
cache, generated `select * from api.projects`, ran it in a read-only
transaction, and shaped the empty result set as JSON.

Look at the headers too:

```sh
curl -i http://localhost:3000/projects
```

```
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Range: 0-0/*
Content-Location: /projects
```

`Content-Range` says `0-0/*` — zero rows returned of an unknown total. The
`*` means the count wasn't requested. (You can request it; that's a later
tutorial.)

## 4. Insert a row

So far `web_anon` can only `select`. Give it insert rights and tell PostgREST
to return what it created:

```sql
grant insert on api.projects to web_anon;
```

```sh
curl http://localhost:3000/projects \
  -H "Content-Type: application/json" \
  -H "Prefer: return=representation" \
  -d '{"name":"Windows 7","client_id":1}'
```

```json
{"id":1,"name":"Windows 7","client_id":1}
```

A few things happened:

- `POST /projects` with a JSON body → an `INSERT`.
- `Prefer: return=representation` → the created row comes back in the body.
- `id` was filled in by Postgres (`serial`); PostgREST returned the full row.

Now `GET /projects` again returns `[{"id":1,"name":"Windows 7","client_id":1}]`.

## 5. Shape the response

You don't have to take `*`. The `select` query param picks columns:

```sh
curl 'http://localhost:3000/projects?select=id,name'
# [{"id":1,"name":"Windows 7"}]
```

Filter with operators (`eq`, `gt`, `lt`, `in`, `like`, …):

```sh
curl 'http://localhost:3000/projects?id=eq.1'
curl 'http://localhost:3000/projects?name=like.Windows*'
```

Order and limit:

```sh
curl 'http://localhost:3000/projects?order=id.desc&limit=2'
```

## 6. Ask for the OpenAPI spec

```sh
curl http://localhost:3000/ -H "Accept: application/openapi+json"
```

PostgREST generates a Swagger 2.0 document *from the schema cache* describing
the exposed tables, columns, and functions. This is your API's self-documenting
index. It is served at the API root (`GET /`) when the `Accept` header
negotiates it (or by default at the root depending on
[`openapi-mode`](../reference/configuration.md)).

## What you learned

- PostgREST does not own your schema — Postgres does.
- A request is: parse → resolve against the schema cache → SQL → transaction → JSON.
- Access control is Postgres `GRANT`/`REVOKE` against the role PostgREST impersonates.
- `select`, filters, `order`, `limit` are query-string params.
- `POST` + JSON body + `Prefer: return=representation` inserts and returns.
- The API root serves a generated OpenAPI spec.

## Next

- [Tutorial: Read & filter](02-read-and-filter.md) — the full read DSL.
- [Tutorial: Create, update, delete](03-create-update-delete.md) — all mutations.
- [Tutorial: Embed relationships](04-embed-relationships.md) — joins via `select`.
- [Tutorial: Add JWT auth](05-add-jwt-auth.md) — per-request roles from tokens.