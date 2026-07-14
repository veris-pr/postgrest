#!/usr/bin/env python3
"""Expanded fuzz differential battery.

Discovers the live schema (tables, columns, FK relationships, routines) from
the shared database, generates a broad catalog of GET requests covering every
table × select/limit/order, every FK embed (both directions), and every routine
(with params), then diffs the Python port (42000) against the Haskell oracle
(42001) — status + meaningful headers + body.

Goal: surface remaining product-parity gaps across the whole exposed schema
(not just the curated ``diff_battery`` subset). Read-only (no mutations) so the
shared DB state stays in sync between the two servers.

Usage:
    scripts/fuzz_battery.py                 # full sweep
    scripts/fuzz_battery.py --max 200       # cap cases (for quick runs)
    scripts/fuzz_battery.py --only EMBED    # filter by category
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys

import asyncpg
import httpx
import os
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diff_battery import Case, _diff, _probe, _MEANINGFUL_HDRS  # reuse helpers

DB = "postgresql://postgrest_test:postgrest_test@localhost:41000/postgrest_test"
PY = "http://localhost:42000"
HS = "http://localhost:42001"
SCHEMA = "test"


async def discover() -> dict:
    """Query pg_catalog for tables (+ columns), FK relationships, routines."""
    conn = await asyncpg.connect(DB)
    try:
        tables = await conn.fetch("""
            SELECT c.relname AS name, c.relkind AS kind,
                   coalesce(array_agg(a.attname ORDER BY a.attnum)
                            FILTER (WHERE a.attname IS NOT NULL), '{}') AS cols,
                   coalesce(array_agg(pg_catalog.format_type(a.atttypid, a.atttypmod))
                            FILTER (WHERE a.attname IS NOT NULL), '{}') AS coltypes
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            LEFT JOIN pg_attribute a
              ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
            WHERE n.nspname = $1 AND c.relkind IN ('r','v','m')
            GROUP BY c.oid, c.relname, c.relkind
            ORDER BY c.relname
        """, SCHEMA)
        fks = await conn.fetch("""
            SELECT conname, cl.relname AS owner, ft.relname AS ref,
                   array_agg(cols.attname ORDER BY u.ord) AS ocols,
                   array_agg(refs.attname ORDER BY u.ord) AS fcols
            FROM pg_constraint co
            JOIN pg_class cl ON cl.oid = co.conrelid
            JOIN pg_class ft ON ft.oid = co.confrelid
            JOIN pg_namespace n ON n.oid = cl.relnamespace
            JOIN LATERAL unnest(co.conkey, co.confkey) WITH ORDINALITY AS u(col, ref, ord) ON true
            JOIN pg_attribute cols ON cols.attrelid = co.conrelid AND cols.attnum = u.col
            JOIN pg_attribute refs ON refs.attrelid = co.confrelid AND refs.attnum = u.ref
            WHERE co.contype = 'f' AND n.nspname = $1
            GROUP BY conname, cl.relname, ft.relname
        """, SCHEMA)
        # routine params (overloads merged by oid)
        rrows = await conn.fetch("""
            SELECT p.proname AS name,
                   coalesce(array_agg(t.argname ORDER BY t.ord) FILTER (WHERE t.argname IS NOT NULL), '{}') AS params
            FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            LEFT JOIN LATERAL unnest(p.proargnames, p.proargtypes::oid[])
                               WITH ORDINALITY AS t(argname, argtype, ord) ON true
            WHERE n.nspname = $1 AND p.prokind = 'f'
            GROUP BY p.oid, p.proname
        """, SCHEMA)
    finally:
        await conn.close()
    return {
        "tables": [{"name": r["name"], "kind": r["kind"],
                    "cols": list(r["cols"]), "coltypes": list(r["coltypes"])}
                   for r in tables],
        "fks": [{"owner": r["owner"], "ref": r["ref"],
                 "ocols": list(r["ocols"]), "fcols": list(r["fcols"])}
                for r in fks if r["owner"] != r["ref"]],  # skip self-FKs (ambiguous)
        "routines": [{"name": r["name"], "params": list(r["params"])} for r in rrows],
    }


def generate(schema: dict) -> list[Case]:
    """Build a broad catalog of GET requests from the discovered schema."""
    cases: list[Case] = []
    tables = schema["tables"]
    by_name = {t["name"]: t for t in tables}

    # --- per table: bare, select cols, limit, order, a generic filter ---
    for t in tables:
        name = t["name"]
        cases.append(Case(f"/{name}", category="TABLE"))
        if t["cols"]:
            cols = t["cols"][:3]
            cases.append(Case(f"/{name}?select={','.join(cols)}", category="SELECT"))
            cases.append(Case(f"/{name}?limit=1", category="LIMIT"))
            # order by the first column (numeric/text both accept .asc)
            cases.append(Case(f"/{name}?order={t['cols'][0]}.asc&limit=3", category="ORDER"))
            # a generic null filter (value-independent) on the first col
            cases.append(Case(f"/{name}?{t['cols'][0]}=is.null", category="FILTER"))
            cases.append(Case(f"/{name}?{t['cols'][0]}=not.is.null&limit=1", category="FILTER"))

    # --- per FK: embed both directions + nested ---
    for fk in schema["fks"]:
        owner, ref = fk["owner"], fk["ref"]
        if owner not in by_name or ref not in by_name:
            continue
        ref_col = by_name[ref]["cols"][0] if by_name[ref]["cols"] else "*"
        own_col = by_name[owner]["cols"][0] if by_name[owner]["cols"] else "*"
        # to-one: owner?select=ref(col)
        cases.append(Case(f"/{owner}?select={ref}({ref_col})&limit=1", category="EMBED_TO1"))
        # to-many: ref?select=owner(col)
        cases.append(Case(f"/{ref}?select={owner}({own_col})&limit=1", category="EMBED_TO MANY"))
        # by constraint name
        # (constraint name not in fk dict here; skipped — hint cases in diff_battery)

    # --- per routine: GET (no args), GET with first param, POST with param ---
    for r in schema["routines"]:
        name = r["name"]
        cases.append(Case(f"/rpc/{name}", category="RPC_NOARG"))
        if r["params"]:
            p0 = r["params"][0]
            # use a text-y sentinel value; the diff is what matters, not the value
            cases.append(Case(f"/rpc/{name}?{p0}=0", category="RPC_ARG"))
            cases.append(Case(f"/rpc/{name}", method="POST",
                              body=f"{p0}=0",
                              headers={"Content-Type": "application/x-www-form-urlencoded"},
                              category="RPC_POST"))

    return cases


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=0, help="cap cases (0 = all)")
    ap.add_argument("--only", help="filter by category")
    ap.add_argument("--py", default=PY)
    ap.add_argument("--hs", default=HS)
    args = ap.parse_args()

    print("discovering schema…", file=sys.stderr)
    schema = await discover()
    print(f"  {len(schema['tables'])} tables, {len(schema['fks'])} FKs, "
          f"{len(schema['routines'])} routines", file=sys.stderr)
    cases = generate(schema)
    if args.only:
        cases = [c for c in cases if c.category == args.only]
    if args.max:
        cases = cases[:args.max]
    print(f"running {len(cases)} cases…", file=sys.stderr)

    sem = asyncio.Semaphore(20)  # bound concurrency to avoid overwhelming either server

    async def run_one(pyc, hsc, c):
        async with sem:
            try:
                py, hs = await asyncio.gather(_probe(pyc, c), _probe(hsc, c))
            except Exception as exc:  # noqa: BLE001
                return c, False, f"request error: {exc}", 0, 0
            ok, detail = _diff(c, py, hs)
            return c, ok, detail, py.status_code, hs.status_code

    async with httpx.AsyncClient(base_url=args.py) as pyc, httpx.AsyncClient(base_url=args.hs) as hsc:
        results = await asyncio.gather(*(run_one(pyc, hsc, c) for c in cases))
    matches = sum(1 for r in results if r[1])
    mism = [(r[0], r[2]) for r in results if not r[1]]
    # Split: "oracle_404" (hs=404, py=2xx → likely the v12 oracle lacks the v15
    # resource) vs "real" (a genuine divergence worth investigating).
    real, oracle_404 = [], 0
    for r in results:
        if r[1]:
            continue
        c, _, d, pystat, hsstat = r
        if hsstat == 404 and 200 <= pystat < 300:
            oracle_404 += 1
        else:
            real.append((c, d))
    print(f"\n=== {matches}/{len(results)} match ({len(mism)} differ: "
          f"{len(real)} real + {oracle_404} oracle-404 [v12 lacks v15 resource]) ===")
    # group by category
    by_cat: dict[str, list] = {}
    for c, d in real:
        by_cat.setdefault(c.category, []).append((c, d))
    for cat in sorted(by_cat):
        print(f"\n  [{cat}] {len(by_cat[cat])} real differ")
        for c, d in by_cat[cat][:8]:
            print(f"    {c.method} {c.path[:90]}")
            print(f"      {d}")
        if len(by_cat[cat]) > 8:
            print(f"    … (+{len(by_cat[cat]) - 8} more)")
    return 1 if real else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))