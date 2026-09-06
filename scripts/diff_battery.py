#!/usr/bin/env python3
"""Comprehensive side-by-side differential battery.

Sends a curated catalog of requests to the Python port (42000) and the Haskell
oracle (42001) — both running against the SAME database + config — and diffs
the status line, the meaningful response headers, and the body byte-for-byte.

Goal: 100% PRODUCT parity (not test parity — Haskell-only tests don't apply).
Every divergence is a real behaviour difference to investigate.

Usage:
    scripts/diff_battery.py            # run the full catalog
    scripts/diff_battery.py --only RPC # filter cases by category
    scripts/diff_battery.py --verbose   # show bodies on mismatch
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from dataclasses import dataclass

import httpx

PY = "http://localhost:42000"
HS = "http://localhost:42001"
SECRET = "reallyreallyreallyreallyverysafe"

# Headers we consider semantically meaningful for parity. Others (Date,
# Server, Content-Length via different chunking) are ignored.
_MEANINGFUL_HDRS = (
    "content-type", "content-range", "content-location", "location",
    "prefer-applied", "www-authenticate", "retry-after", "vary",
    "content-profile", "accept-profile", "server-timing",
)


def _jwt(claims: dict) -> str:
    import jwt
    return jwt.encode(claims, SECRET, algorithm="HS256")


@dataclass
class Case:
    path: str
    method: str = "GET"
    category: str = "READ"
    headers: dict | None = None
    body: str | None = None
    note: str = ""
    # ``lenient_body``: compare status + headers only (OpenAPI root differs
    # between v12 oracle and v15 port by design).
    lenient_body: bool = False

    @property
    def key(self) -> str:
        return f"{self.method} {self.path}"


# ---------------------------------------------------------------------------
# Catalog — exercise every feature area against the shared spec DB.
# ---------------------------------------------------------------------------

CATALOG: list[Case] = []

def _add(path, **kw): CATALOG.append(Case(path=path, **kw))
def _cat(category, cases):
    for c in cases:
        c = c if isinstance(c, Case) else Case(path=c)
        c.category = category
        CATALOG.append(c)


# --- READS: filters (every operator) ---
_filters = [
    "projects?id=eq.1", "projects?id=neq.1", "projects?id=gt.2", "projects?id=gte.2",
    "projects?id=lt.4", "projects?id=lte.4", "projects?id=in.(1,3,5)",
    "projects?id=not.in.(1,2)", "projects?name=like.Windows*",
    "projects?name=ilike.windows*", "projects?name=not.like.*x*",
    "projects?client_id=is.null", "projects?client_id=not.is.null",
    "projects?id=eq.1&client_id=eq.1", "projects?and=(id.gt.1,id.lt.4)",
    "projects?or=(id.eq.1,id.eq.5)", "projects?not.and=(id.gt.1,id.lt.4)",
    "projects?not.or=(id.eq.1,id.eq.5)", "projects?id=eq.1&id=eq.2",
    "projects?name=eq.Windows 7", "projects?name=is.null",
]
_cat("FILTER", _filters)

# --- READS: order / limit / offset / range ---
_order = [
    "projects?order=id.asc", "projects?order=id.desc", "projects?order=name.asc",
    "projects?order=id.desc.nullsfirst", "projects?order=name.desc.nullslast",
    "projects?order=id.asc&limit=2", "projects?limit=2", "projects?limit=2&offset=1",
    "projects?limit=0", "projects?order=id.asc, name.desc",
    "projects?select=id&order=id.desc&limit=2&offset=1",
]
_cat("ORDER", [Case(path=c, headers={"Range": "0-3"}) for c in [
    "projects", "projects?order=id.desc",
]] + [Case(path="projects", headers={"Range": "0-1"}, note="Range header"),
      Case(path="projects", headers={"Range": "0-4"}, note="full range"),
      Case(path="projects", headers={"Prefer": "count=exact"}, note="count=exact"),
      Case(path="projects", headers={"Range": "0-1", "Prefer": "count=exact"})])

# --- READS: select (columns, json path, cast, rename, aggregates) ---
_select = [
    "projects?select=id,name", "projects?select=*",
    "projects?select=id,name,client_id",
    "items?select=id,data", "items?select=data->>second",
    "projects?select=project_id:id", "projects?select=id:pid,name",
    "complex_items?select=arr,sum::int",
    "complex_items?select=max(id),min(id),sum(id)",
    "complex_items?select=id&order=id.asc&limit=1",
]
_cat("SELECT", _select)

# --- READS: resource embedding ---
_embed = [
    "projects?select=id,client(id,name)",
    "projects?select=id,client(name)&limit=2",
    "clients?select=id,name,projects(id)",
    "clients?select=id,projects(id,name)&limit=1",
    "projects?select=id,client(name,projects(id))&limit=1",
    "clients?select=id,projects(id)&projects.order=id.asc&limit=1",
    "clients?select=id,projects!client(id)&limit=1",
    "projects?select=id,client!client(id)&limit=1",
    "projects?select=id,...client(name)&limit=2",
    "projects?select=id,...client(*)&limit=1",
    "users?select=id,...projects(name)&limit=2",
    "projects?select=id,users(id)&limit=2",
    "users?select=id,projects(id)&limit=2",
    "projects?select=id,users!inner(id)&limit=2",
    "projects?select=id,name,...client(*),users(id)&limit=1",
]
_cat("EMBED", _embed)

# --- READS: CSV + content negotiation ---
_cat("MEDIA", [
    Case("projects?select=id,name&limit=2", headers={"Accept": "text/csv"}, note="CSV"),
    Case("projects?select=id&limit=2", headers={"Accept": "text/csv"}, note="CSV single col"),
    Case("projects?limit=2", headers={"Accept": "application/json"}, note="JSON explicit"),
])

# --- READS: HEAD ---
_cat("HEAD", [
    Case("projects", method="HEAD"), Case("projects?limit=2", method="HEAD"),
    Case("projects?select=id", method="HEAD"),
])

# --- READS: errors ---
_err_read = [
    "nonexistent_table", "projects?select=id,nonexistent",
    "projects?select=*,nonexistent(*)", "projects?id=bad.op",
    "projects?order=nonexistent.asc",
]
_cat("ERR_READ", _err_read)

# --- MUTATIONS: insert / update / delete / upsert ---
def _mut(cases): _cat("MUTATE", cases)

_mut([
    Case("projects", method="POST", body='{"name":"t1","client_id":1}',
         headers={"Content-Type": "application/json", "Prefer": "return=representation"}),
    Case("projects", method="POST", body='{"name":"t2","client_id":1}',
         headers={"Content-Type": "application/json", "Prefer": "return=minimal"}),
    Case("projects", method="POST", body='[{"name":"arr1"},{"name":"arr2"}]',
         headers={"Content-Type": "application/json", "Prefer": "return=representation"}),
    Case("projects?name=eq.t1", method="PATCH", body='{"name":"t1_updated"}',
         headers={"Content-Type": "application/json", "Prefer": "return=representation"}),
    Case("projects?name=eq.t2", method="DELETE",
         headers={"Prefer": "return=representation"}),
])
# PUT upsert (uses PK) — pick an existing id to update
_mut([
    Case("projects", method="POST", body='{"id":9001,"name":"upsert1"}',
         headers={"Content-Type": "application/json", "Prefer": "return=representation",
                  "Prefer": "resolution=merge-duplicates"}),
])

# --- RPC ---
_cat("RPC", [
    Case("/rpc/getallprojects"),
    Case("/rpc/getproject?id=1"),
    Case("/rpc/getproject", method="POST", body='{"id":1}',
         headers={"Content-Type": "application/json"}),
    Case("/rpc/get_guc_value?name=search_path"),
    Case("/rpc/get_guc_value?name=statement_timeout"),
    Case("/rpc/getallprojects?limit=2"),
    Case("/rpc/get_projects_above?id=1"),
    Case("/rpc/getproject?id=999999", note="not found / empty"),
    Case("/rpc/getproject", method="POST", body='id=1',
         headers={"Content-Type": "application/x-www-form-urlencoded"}, note="form-urlencoded"),
    Case("/rpc/nonexistent_func"),
    Case("/rpc/getproject?badarg=1", note="no matching overload"),
])

# --- AUTH ---
_cat("AUTH", [
    Case("projects?limit=1", note="anon (no token)"),
    Case("projects?limit=1", headers={"Authorization": "Bearer " + _jwt({"role": "postgrest_test_author"})},
         note="HS role token"),
    Case("projects?limit=1", headers={"Authorization": "Bearer bad.token.here"},
         note="malformed token"),
    Case("projects?limit=1", headers={"Authorization": "Bearer " + _jwt({"role": "postgrest_test_author", "exp": 1})},
         note="expired token"),
])

# --- ADMIN ---
_cat("ADMIN", [
    Case("/ready"), Case("/live"), Case("/config"), Case("/metrics"),
])

# --- OpenAPI root (lenient — v12 vs v15 differ by design) ---
_cat("OPENAPI", [
    Case("/", note="root spec", lenient_body=True),
])


async def _probe(client: httpx.AsyncClient, case: Case) -> httpx.Response:
    return await client.request(
        case.method, case.path, headers=case.headers or {},
        content=case.body.encode() if case.body else None,
        timeout=30.0,
    )


def _hdrs(resp: httpx.Response) -> dict:
    return {k: v for k, v in resp.headers.items() if k.lower() in _MEANINGFUL_HDRS}


def _diff(case: Case, py: httpx.Response, hs: httpx.Response) -> tuple[bool, str]:
    """Return (match, detail). Compare status + meaningful headers + body."""
    diffs = []
    if py.status_code != hs.status_code:
        diffs.append(f"status py={py.status_code} hs={hs.status_code}")
    pyh, hsh = _hdrs(py), _hdrs(hs)
    if pyh != hsh:
        diffs.append(f"headers py={pyh} hs={hsh}")
    if not case.lenient_body:
        if py.content != hs.content:
            diffs.append("body differs")
    if not diffs:
        return True, ""
    return False, "; ".join(diffs)


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="filter by category")
    ap.add_argument("--verbose", action="store_true", help="show bodies on mismatch")
    ap.add_argument("--py", default=PY)
    ap.add_argument("--hs", default=HS)
    args = ap.parse_args()

    cases = [c for c in CATALOG if not args.only or c.category == args.only]
    async with httpx.AsyncClient(base_url=args.py) as pyc, httpx.AsyncClient(base_url=args.hs) as hsc:
        results = await asyncio.gather(*(_run(pyc, hsc, c) for c in cases))
    matches = sum(1 for _, m, _ in results if m)
    mismatches = [(c, d) for c, m, d in results if not m]
    print(f"\n=== {matches}/{len(results)} match ({len(mismatches)} differ) ===")
    for c, detail in mismatches:
        print(f"  [{c.category}] {c.method} {c.path}  {c.note}")
        print(f"      {detail}")
    return 1 if mismatches else 0


async def _run(pyc, hsc, case: Case) -> tuple[Case, bool, str]:
    try:
        py, hs = await asyncio.gather(_probe(pyc, case), _probe(hsc, case))
    except Exception as exc:  # noqa: BLE001
        return case, False, f"request error: {exc}"
    ok, detail = _diff(case, py, hs)
    return case, ok, detail


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))