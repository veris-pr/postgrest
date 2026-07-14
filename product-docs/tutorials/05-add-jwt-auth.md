# Tutorial: Add JWT auth

**Goal:** move from "everyone is anonymous" to per-request roles chosen by a
JWT, so Postgres row-level security can scope data per user.

Builds on [Serve your first API](01-serve-your-first-api.md). You should be
comfortable granting Postgres privileges to roles.

## 1. The model

PostgREST never has its own user database. Authentication = verify a JWT and
read a **role claim** out of it; that role name is a *Postgres role* PostgREST
impersonates for the transaction. Authorisation is entirely Postgres
`GRANT`/`REVOKE` and (optionally) row-level security.

So the chain is:

```
client signs JWT with your secret
   ─▶ PostgREST verifies signature + claims
   ─▶ extracts the role (a Postgres role name)
   ─▶ SET LOCAL ROLE <role> for the transaction
   ─▶ Postgres enforces GRANTs and RLS policies
```

## 2. Create Postgres roles for users

```sql
-- the role PostgREST connects as (the authenticator)
create role authenticator noinherit login password 'secret';
-- per-user roles the authenticator may switch into
create role user_a nologin;
create role user_b nologin;
grant user_a to authenticator;   -- lets authenticator SET ROLE user_a
```

`noinherit` on the authenticator is important: PostgREST switches role per
request, it does not want the authenticator to *inherit* all user rights
directly.

## 3. Set the JWT secret

```sh
PGRST_JWT_SECRET='reallyreallyreallyreallyverysafe'   # HS256 symmetric secret
PGRST_DB_ANON_ROLE=authenticator
```

With a secret set, PostgREST verifies any `Authorization: Bearer <jwt>`
header. With no header, it uses `PGRST_DB_ANON_ROLE` (the anonymous fallback).

The secret can be base64-encoded (`PGRST_JWT_SECRET_IS_BASE64=true`). RS/ES
asymmetric keys via a JWK set are supported too (see
[Reference: configuration](../reference/configuration.md)).

## 4. Issue a token with a role claim

By default PostgREST reads the role from the JWT path `$.role`. Sign a token:

```sh
TOKEN=$(echo -n '{"role":"user_a"}' | ...sign HS256 with your secret...)
curl .../projects -H "Authorization: Bearer $TOKEN"
```

(Use `jwt.encode({"role":"user_a"}, SECRET, algorithm="HS256")` in Python, or
`jose`/`openssl`.)

Now PostgREST runs the request as `user_a`. Grant `user_a` the privileges you
want it to have; grant `user_b` different ones. The same endpoint returns
different rows depending on the token.

## 5. Move RLS to the database

With roles per request, turn on row-level security and write policies:

```sql
alter table api.projects enable row level security;

create policy "user_a sees own" on api.projects
  for select to user_a
  using (current_setting('request.jwt.claim.id', true)::int = owner_id);
```

PostgREST exposes every JWT claim as a `request.jwt.claim.<name>` GUC (and the
whole claims object as `request.jwt.claims`) for the transaction. RLS policies
read them with `current_setting(..., true)`. The `id` in the token becomes a
per-row filter — no PostgREST code involved.

## 6. Configure the role claim path and audience

```
PGRST_JWT_ROLE_CLAIM_KEY='.role'      # JSPath into the claims; default .role
PGRST_JWT_AUD='your-audience'         # optional aud validation
```

Validate standard claims (`exp`, `nbf`, `iat`, `aud`) by setting the relevant
config; PostgREST rejects expired/early/audience-mismatch tokens with
`401`/`PGRST303`.

## 7. What the errors look like

| Failure | Code | Status |
|---|---|---|
| No token, anon role not configured | `PGRST302` | `401` |
| Bad signature / malformed | `PGRST301` | `401` |
| Expired / not-yet-valid / bad aud | `PGRST303` | `401` |
| Secret not set but token sent | `PGRST300` | `500` |

All `401`s from JWT errors carry `WWW-Authenticate: Bearer`.

## 8. Cache verification (optional)

```
PGRST_JWT_CACHE_MAX_ENTRIES=1000
```

Repeated identical tokens are verified once and cached; useful under load.
Cleared automatically when the secret reloads.

## What you learned

- Auth = verify JWT → read role claim → `SET LOCAL ROLE` → Postgres enforces.
- Roles are Postgres roles; `GRANT`/`REVOKE`/RLS are the access control.
- Claims are exposed as `request.jwt.claim.*` GUCs for RLS policies.
- `PGRST_JWT_SECRET` enables verification; anon role is the no-header fallback.
- Errors are PGRST30X/401 with `WWW-Authenticate: Bearer`.

## Next

- [Explain: Authentication & RLS](../explanations/authentication-and-rls.md)
- [How-to: enable CORS](../how-tos/enable-cors.md)
- [Reference: configuration](../reference/configuration.md) (all JWT options)