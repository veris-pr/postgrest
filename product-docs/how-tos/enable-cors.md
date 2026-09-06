# How-to: enable CORS

**Task:** let a browser on another origin call your API.

Assumes [Tutorial: Serve your first API](../tutorials/01-serve-your-first-api.md).

## Configure allowed origins

```sh
PGRST_SERVER_CORS_ALLOWED_ORIGINS="https://app.example.com,https://staging.example.com"
```

Comma-separated list. With this set, PostgREST emits `Access-Control-Allow-
Origin` for matching origins and handles the `OPTIONS` preflight.

## Wildcard

Omit the setting → no CORS headers (browsers block cross-origin). There is no
`*` mirror-all mode for security; list the origins you trust. (Browsers don't
send credentials with `*` anyway.)

## Preflight (`OPTIONS`)

PostgREST responds to `OPTIONS` requests with:

```
Access-Control-Allow-Methods: GET, POST, PATCH, PUT, DELETE, OPTIONS, HEAD
Access-Control-Allow-Headers: Authorization, Content-Type, Accept, ...
Access-Control-Allow-Origin: <origin>      (if matched)
Access-Control-Max-Age: 86400
```

You don't define routes or write preflight handlers — it's built in.

## Credentials

If your client sends cookies/credentials, the response must carry an explicit
origin (not `*`) and the client must use `credentials: 'include'`. List the
exact origin in `PGRST_SERVER_CORS_ALLOWED_ORIGINS`.

## Exposed headers

`Content-Range`, `Content-Location`, `Preference-Applied`, `Location`,
`Server-Timing` (when enabled) are exposed to JS via
`Access-Control-Expose-Headers` automatically.

## Gotchas

- CORS is a *browser* security feature. Non-browser clients (curl, servers)
  ignore it.
- Don't use CORS as your only access control — it's enforced client-side.
  Pair with [JWT auth](../tutorials/05-add-jwt-auth.md) and Postgres `GRANT`.
- A trailing slash or scheme mismatch (`http` vs `https`) on an origin will
  fail to match.