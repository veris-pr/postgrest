# PostgREST — Product Documentation

This is the developer documentation set for **PostgREST** the product — a
standalone HTTP server that turns an existing PostgreSQL database into a REST
API. No ORM, no hand-written handlers. The database schema *is* the API.

It is organised by the [Diátaxis framework](https://diataxis.fr/) — four
documentation modes, each with a different job:

| Mode | Purpose | Read it when… | Folder |
|---|---|---|---|
| **Tutorials** | learning-oriented; get a beginner from zero to working | you are new and want to be shown a path | [`tutorials/`](tutorials/) |
| **How-to guides** | task-oriented; solve a specific problem | you have a goal and need the steps | [`how-tos/`](how-tos/) |
| **Explanation** | understanding-oriented; why, context, trade-offs | you want a mental model, not steps | [`explanations/`](explanations/) |
| **Reference** | information-oriented; describe the thing mechanically | you need to look something up | [`reference/`](reference/) |

> Rules of this set: each document belongs to exactly one mode (we don't mix
> tutorial steps with reference tables in the same page). All four modes exist
> — an absent mode is a gap worth filling. Structure follows the reader's
> intent, not the code layout.

## Start here

- **New to PostgREST?** Do the [first tutorial](tutorials/01-serve-your-first-api.md).
  It walks you from an empty database to a live REST API in a few minutes.
- **Know the basics, want a feature?** Browse [how-tos](how-tos/).
- **Want to understand how it works?** Start with
  [Architecture & request pipeline](explanations/architecture-and-request-pipeline.md).
- **Need an exact spec?** Go to [reference](reference/).

## What PostgREST is (and is not)

PostgREST is a **thin, schema-driven HTTP layer over PostgreSQL**.

- You define tables, views, foreign keys, and functions in Postgres.
- PostgREST introspects that schema at startup into an in-memory *schema cache*.
- Every HTTP request is parsed, turned into parameterised SQL, executed in a
  short transaction, and shaped into JSON. **It writes no SQL of its own** —
  the query string DSL is a declarative projection of SQL over the exposed
  schema.

It is **not**:

- an ORM or migration tool. You design the schema in Postgres.
- a generic backend framework. There are no routes to register, no controllers
  to write, no serializers to maintain. The API surface is derived from the DB.
- a JSON-over-Postgres protocol. It speaks HTTP/REST; Postgres is the source of
  truth for data *and* API shape.

## 60-second mental model

```
HTTP request ── parse ──▶ plan (resolve against schema cache) ──▶ SQL ──▶ tx ──▶ JSON response
                              │
                              └── the schema cache = the routing table + the type system
```

Three things can reject a request before or during the DB call: the parser
(bad query string), the planner (unknown table / no relationship), the
transaction (DB error). Every other outcome is a JSON response with
status-coded headers. Read
[Architecture & request pipeline](explanations/architecture-and-request-pipeline.md)
for the full version.