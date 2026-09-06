# Explain: The schema cache

**Why this exists:** the schema cache is the thing that makes PostgREST
schema-driven rather than code-driven. Understanding it unlocks embedding,
column-aware filtering, RPC, and OpenAPI generation.

## What it is

At startup (and on each reload) PostgREST queries PostgreSQL's system catalogs
and builds an in-memory map of everything it exposes:

- **Tables and views** — name, schema, columns (name, type, nullability), PKs.
- **Foreign-key relationships** — including the reverse direction and
  synthesised many-to-many links through junction tables.
- **Functions (routines)** — name, parameters (name + type), return kind
  (scalar / composite / void / setof), volatility.
- **Representations / media handlers** — how types serialise.
- **Timezones, pg version** — auxiliary.

This is *not* a cache of user data — only of the *shape* of the database. It
is pure metadata, derived from `pg_catalog` / `information_schema`.

## Why it exists

The alternative — querying the catalogs per request — would be both slow and
racey. Loading once means:

- **Routing is a lookup.** `/projects` resolves to `api.projects` by dict
  lookup, not a catalog query.
- **Filtering is type-aware.** `?id=eq.1` knows `id` is `int4`, so it casts the
  parameter correctly. `?tags=cs.["a"]` knows `tags` is `text[]`.
- **Embedding needs no extra round-trip.** The FK graph is already in memory;
  `select=clients(name)` resolves to a join without asking the DB.
- **OpenAPI is generated, not maintained.** The spec at `/` is computed from
  the cache.

## How it's built

PostgREST issues a batch of catalog queries — the same set the Haskell
original issues. Conceptually:

| Need | Source |
|---|---|
| Tables/views + columns + types | `pg_class` × `pg_attribute` × `format_type` |
| PKs / FKs | `pg_constraint` (`contype = 'p'`/`'f'`) |
| Functions + params + return | `pg_proc` × `pg_namespace` × `pg_type` |
| M2M junctions | derived: junction tables whose PK is a subset of two FKs |
| Representations/media handlers | `pg_catalog` + media-handler config |

Results are assembled into typed records (`Table`, `Column`, `Relationship`,
`Routine`, …) held on `AppState.schema_cache`.

## Many-to-many is synthesised

There is no `M2M` catalog row. PostgREST detects M2M by looking for a *junction*
table that holds two FKs and whose primary key is the union (or subset) of
those FKs' columns. When found, a synthetic `Relationship` is added in *both*
directions, carrying the junction + the swapped join columns. That's why
`select=tags(name)` from `articles` "just works" through `article_tags`
without you naming the junction. See [Resource embedding](resource-embedding.md).

## Cardinality decides shape

A single FK is two relationships depending on which side you stand:

- From the **child** (the table holding the FK): **to-one** → nested *object*.
- From the **parent** (the referenced table): **to-many** → nested *array*.

The cache stores the FK once and the planner derives the right direction when
you write `select=rel(...)`.

## When it reloads

- On startup.
- On `NOTIFY pgrst, 'reload schema'` (or empty payload) — debounced.
- On `SIGUSR1`, or the admin `/reload` endpoint.
- Implicitly after `reload config` (serial ordering ensures the new schema
  reload sees the new config).

Reload is **debounced**: a burst of notifications triggers one reload, not a
storm. In-flight requests keep using the old cache until they finish; the new
cache is swapped in atomically.

## Consistency model

The cache is **eventually consistent** with the database. DDL applied in
Postgres is invisible to PostgREST until a reload. This is deliberate: serving
against a stale-but-stable cache is safer than racing catalog reads per
request. The cost is one extra moving part (the reload trigger) — which is why
the LISTEN/NOTIFY mechanism exists.

## What this means for you

- If a new table or column isn't showing up: reload (`notify pgrst, 'reload
  schema'`).
- If an embed fails with `PGRST200` (no relationship): the FK isn't there, or
  it's in a schema you didn't expose (`PGRST_DB_SCHEMAS`).
- If a function isn't found (`PGRST202`): it's not in an exposed schema, or its
  args don't match, or it's not `SECURITY DEFINER`-visible to the role.

## Cross-references

- [Architecture & request pipeline](architecture-and-request-pipeline.md)
- [Resource embedding](resource-embedding.md) — uses the FK graph.
- [How-to: auto-reload on schema change](../how-tos/auto-reload-on-schema-change.md)