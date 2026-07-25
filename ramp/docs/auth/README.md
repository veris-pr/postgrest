# Docs — Auth

Module guide: [../../modules/auth/README.md](../../modules/auth/README.md)
· Work order: [../../modules/auth/HOWTO.md](../../modules/auth/HOWTO.md)
· Phase: 8

**Ports:** `src/PostgREST/Auth.hs and src/PostgREST/Auth/*`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 8 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `forge-a-token-that-fails.md` | 8 | planned | Build a token that should be rejected, then find the line that rejects it. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `use-a-nested-role-claim.md` | 8 | planned | Configure a role claim that lives inside a nested object. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `claims.md` | 8 | planned | Scope ledger: every claim read, every algorithm supported, port status. |
| `jwt-config.md` | 8 | planned | Secret, JWKS, audience, role claim key, cache size. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `jwt-to-role.md` | 8 | planned | The path from an Authorization header to a Postgres role, and every point that can refuse. |
| `why-caching-verified-tokens-is-safe.md` | 8 | planned | Caching a verification result sounds unsafe. The argument that it is not, and the expiry that makes it true. |
