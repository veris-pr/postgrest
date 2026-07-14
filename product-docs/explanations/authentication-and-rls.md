# Explain: Authentication & row-level security

**Why this exists:** PostgREST's security model is unusual — it has no user
database and no auth middleware of its own. Understanding the role
impersonation + RLS split is what makes it safe.

## The chain

```
client signs JWT
   ─▶ PostgREST verifies signature + claims (Auth stage)
   ─▶ extracts a Postgres role name from a claim (default $.role)
   ─▶ MainTx: SET LOCAL ROLE <role> for the request's transaction
   ─▶ Postgres enforces GRANT/REVOKE + RLS policies under that role
```

PostgREST connects to Postgres as a single *authenticator* role
(`noinherit`). For each request it switches to the *user role* named in the
JWT. The authenticator must be `GRANT`-ed the right to switch into each user
role (`grant user_a to authenticator`). `noinherit` matters: you do *not*
want the authenticator to permanently inherit all user rights — only to be
*able* to switch into them per request.

## No token → anonymous role

Without an `Authorization: Bearer` header, PostgREST uses
`PGRST_DB_ANON_ROLE`. If that isn't configured and a request needs auth, you
get `401`/`PGRST302`. The anon role is just a Postgres role like any other —
`GRANT` it the privileges an unauthenticated visitor should have.

## JWT verification

`PGRST_JWT_SECRET` enables verification. The token is decoded, the signature
checked against the secret (HS256/384/512), and standard claims validated
(`exp`, `nbf`, `iat`, optional `aud` via `PGRST_JWT_AUD`). Failures map to
`PGRST301` (decode) or `PGRST303` (claims), both `401` with
`WWW-Authenticate: Bearer`. The role is read from `PGRST_JWT_ROLE_CLAIM_KEY`
(default `.role`) — a JSPath into the claims.

## Claims become GUCs — this is the RLS bridge

For the transaction, PostgREST sets:

- `request.jwt.claims` — the whole claims object as JSON.
- `request.jwt.claim.<name>` — one GUC per top-level claim.

RLS policies read them with `current_setting('request.jwt.claim.id', true)`
and use the value in a `USING`/`WITH CHECK` clause. This is how a row's
ownership or tenant id, encoded in the token, becomes a row filter enforced
*by Postgres*, not by PostgREST:

```sql
alter table api.projects enable row level security;

create policy "owner sees own" on api.projects
  for select to user_a
  using (
    current_setting('request.jwt.claim.id', true)::int = owner_id
  );
```

Now `user_a` only sees rows where `owner_id` matches their token's `id`. No
PostgREST code; no way for the client to bypass it (RLS is enforced even when
the role owns the table, unless `BYPASSRLS` is set).

## Why split it this way

- **PostgREST verifies tokens; Postgres enforces data access.** Crypto is
  fiddly; PostgREST does it once. Data scoping is relational; Postgres is built
  for it. Each does what it's good at.
- **One source of truth for permissions.** A DBA sees the whole access model
  in `GRANT`s and policies, not split across an app config.
- **No server-side session.** Each request carries its own credential
  (JWT) → horizontally scalable, no session store.
- **Roles, not users.** PostgREST never learns "who" the user is; it learns
  *which role to become*. User identity is whatever you put in claims; RLS
  decides what that identity can see.

## What PostgREST does *not* do

- It does not issue tokens. Your auth service signs JWTs.
- It does not store users. Postgres roles + your token claims are the user model.
- It does not implement endpoint-level permissions. Use `GRANT` on tables /
  functions, or RLS policies, or both.
- It does not rotate secrets automatically. Reload config (NOTIFY/signal)
  re-reads `PGRST_JWT_SECRET` and clears the JWT cache.

## JWT cache

`PGRST_JWT_CACHE_MAX_ENTRIES=1000` caches `token → AuthResult` to avoid
re-verifying repeated tokens under load. Cleared on secret reload. There is
no TTL eviction in the basic case.

## Asymmetric keys (RS/ES) and JWK sets

Beyond the symmetric HS secret, PostgREST supports RS/ES verification via a
JWK set (the `PGRST_JWT_SECRET` can point at a JWK document). This lets you
verify tokens signed by an external IdP without sharing a symmetric secret.

## Cross-references

- [Tutorial: Add JWT auth](../tutorials/05-add-jwt-auth.md)
- [Architecture & request pipeline](architecture-and-request-pipeline.md) —
  where Auth sits.
- [Reference: configuration](../reference/configuration.md) — all `PGRST_JWT_*`.