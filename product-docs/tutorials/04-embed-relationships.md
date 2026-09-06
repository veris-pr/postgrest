# Tutorial: Embed relationships

**Goal:** traverse foreign-key relationships in a single request and shape
nested objects/arrays — PostgREST's headline feature, often called "resource
embedding".

Builds on [Read & filter](02-read-and-filter.md). Examples use:

```sql
create table api.clients (id serial primary key, name text);
create table api.projects (
  id serial primary key, name text, client_id int references api.clients(id)
);
```

## 1. The idea

A `projects` row points at its `client` via `client_id`. To fetch a project
*and* its client in one request, name the related table in `select`:

```sh
curl '.../projects?select=id,name,clients(name)&limit=2'
# [
#   {"id":1,"name":"Windows 7","clients":{"name":"Microsoft"}},
#   {"id":2,"name":"Windows 10","clients":{"name":"Microsoft"}}
# ]
```

PostgREST sees `clients` in `select`, finds the foreign key
`projects.client_id → clients.id` in the schema cache, and generates a
`LEFT JOIN LATERAL` that produces the nested object. **No `?client_id=` needed
— the join comes from the FK.**

The shape follows cardinality:

- **to-one** (many projects → one client; the FK is on the *child*): a nested
  **object**.
- **to-many** (one client → many projects; the reverse direction): a nested
  **array**.

So from `clients` you can go the other way:

```sh
curl '.../clients?select=id,name,projects(name)'
# [{"id":1,"name":"Microsoft","projects":[{"name":"Windows 7"},...]}]
```

## 2. Many-to-many

If a junction table holds two FKs, PostgREST detects the M2M relationship and
lets you traverse it without naming the junction:

```sql
create table api.article_tags (article_id int references api.articles(id),
                               tag_id int references api.tags(id));
```

```sh
curl '.../articles?select=id,tags(name)'
# [{"id":1,"tags":[{"name":"postgres"}, {"name":"rest"}]}]
```

The junction is implicit. The schema cache synthesises the M2M relationship
from the two FKs (see [The schema cache](../explanations/the-schema-cache.md)).

## 3. Filter, order, paginate *inside* an embed

Embeds accept their own modifiers in `!()`:

```sh
?select=id,name,clients(name),projects(name)!order(name.asc)!limit(3)
```

And you can filter the *parent* by a property of the child:

```sh
?select=id,name,clients(name)&clients.name=like.Mi*
```

This filters `projects` to those whose embedded `clients.name` matches, without
flattening the embed.

## 4. `!inner` to drop parent rows with no match

By default embeds use `LEFT JOIN` — parents with no matching child get
`null` (to-one) or `[]` (to-many). `!inner` switches to `INNER JOIN` and drops
parents with no embed:

```sh
?select=id,name,clients(name)!inner
```

## 5. Spread: flatten an embed into the parent

`...rel(...)` flattens the embedded relation's columns into the parent row
instead of nesting them under a key:

```sh
?select=id,name,...clients(name)
# [{"id":1,"name":"Windows 7","name":"Microsoft"}, ...]   (client name inlined)
```

Useful for denormalised views; mind the column-name collisions (alias to
avoid: `client_name:...clients(name)`).

## 6. Disambiguate when multiple FKs exist

If two tables have more than one FK between them, PostgREST can't pick. You get
a `300`/`PGRST201` with candidate relationships in `details` and a hint naming
the constraints. Disambiguate with the `!hint` form, naming the constraint:

```sh
?select=id,name,clients(name)!client_id_fkey
```

## 7. Go deep

Embeds recurse — nest them:

```sh
?select=id,name,clients(name,projects(name))
```

Each level is its own read plan; the query builder emits nested `LATERAL`
joins.

## What you learned

- Name a related table in `select` → PostgREST follows the FK automatically.
- Cardinality decides object (to-one) vs array (to-many).
- M2M is detected from the junction's two FKs; you don't name the junction.
- `!order()`, `!limit()`, `!inner`, `!hint`, and `...` spread control embed shape.
- Filter parents by embed properties; embeds recurse.

## Next

- [Explain: Resource embedding](../explanations/resource-embedding.md) (how the SQL is generated)
- [How-to: shape the response with select](../how-tos/shape-response-with-select.md)
- [Tutorial: Add JWT auth](05-add-jwt-auth.md)