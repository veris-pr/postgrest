# Reference: HTTP headers

Headers PostgREST reads and emits.

## Request headers (read)

| Header | Purpose |
|---|---|
| `Authorization: Bearer <jwt>` | JWT for role impersonation. |
| `Accept: <media>` | response media type negotiation. |
| `Accept-Profile: <schema>` | select read schema (multi-schema). |
| `Content-Type: <media>` | request body media type. |
| `Content-Profile: <schema>` | select write/RPC schema. |
| `Prefer: <directives>` | count / return / resolution / handling / tx / max-affected. |
| `Range: <start>-<end>` | pagination (RFC 7233). |
| `Origin` | CORS origin (preflight). |
| `If-None-Match: <etag>` | conditional GET (when ETag enabled). |

## Response headers (emitted)

| Header | When |
|---|---|
| `Content-Type: <media>; charset=utf-8` | always |
| `Content-Length` | always |
| `Content-Range: <start>-<end>/<total|*>` | reads + mutations with count |
| `Content-Location: /<path>?<canonical-query>` | reads |
| `Location: /<table>?<filter>` | `201 Created` (insert) |
| `Preference-Applied: <directives>` | when a `Prefer` directive took effect |
| `Vary: <headers>` | cache hints |
| `ETag` / `Cache-Control` | when caching enabled |
| `Server-Timing: jwt;dur=…,parse;dur=…,…` | when `server-timing-enabled` |
| `WWW-Authenticate: Bearer` | on JWT `401`s |
| `Retry-After: 1` | on `503` (cache not ready) |
| `Access-Control-Allow-Origin` | CORS preflight/actual |
| `Access-Control-Allow-Methods` / `…-Headers` / `…-Max-Age` | CORS preflight |
| `Access-Control-Expose-Headers` | CORS actual |

## `Prefer` directives

| Directive | Values |
|---|---|
| `count` | `exact` / `planned` / `estimated` |
| `return` | `representation` / `minimal` / `headers-only` |
| `resolution` | `merge-duplicates` / `ignore-duplicates` |
| `handling` | `strict` / `lenient` |
| `tx` | `commit` / `rollback` |
| `max-affected` | integer |

Comma-separated: `Prefer: return=representation, count=exact`.

## GUC-driven overrides (from functions)

A function may set `response.status` and `response.headers` (GUCs) inside the
transaction; PostgREST applies them: status is *replaced*, headers are
*extended* (existing names preserved). See
[How-to: custom headers/status](../how-tos/expose-custom-headers-status-from-functions.md).