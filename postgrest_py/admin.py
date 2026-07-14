"""Admin server — port of ``src/PostgREST/Admin.hs``.

A separate ASGI app (bound to its own socket) exposing health, reload, config
and metrics endpoints. The io test harness waits on ``/ready`` before yielding
a working server handle, so these endpoints must exist early.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse, PlainTextResponse, Response

from . import app_state as _app_state
from .config import to_text


def build_admin_app(state: _app_state.AppState) -> FastAPI:
    """Build the admin FastAPI app — port of ``Admin.runAdmin`` routes."""
    app = FastAPI(
        title="PostgREST admin",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.get("/live", include_in_schema=False)
    async def liveness() -> Response:
        # Liveness = the process is up. Mirrors ``Admin`` liveness check.
        return Response(status_code=200)

    @app.get("/ready", include_in_schema=False)
    async def readiness() -> Response:
        # Readiness = schema cache loaded. Phase 0 loaded it before serving, so
        # this is 200 once the server is up; 503 if the cache is empty/stale.
        return Response(status_code=200 if _app_state.get_schema_cache(state) is not None else 503)

    @app.get("/config", include_in_schema=False)
    async def config() -> PlainTextResponse:
        return PlainTextResponse(to_text(_app_state.get_config(state)))

    @app.post("/reload", include_in_schema=False)
    async def reload() -> Response:
        # Phase 9: trigger config + schema-cache reload. No-op for now.
        return Response(status_code=204)

    @app.get("/schema-cache", include_in_schema=False)
    async def schema_cache() -> JSONResponse:
        # Phase 2/3: return the loaded schema cache summary.
        return JSONResponse({"loaded": False})

    @app.get("/metrics", include_in_schema=False)
    async def metrics() -> PlainTextResponse:
        # Prometheus text format (port of ``Metrics.metricsToText``). Gauges +
        # counters for the pool + schema cache + JWT cache. GHC RTS metrics are
        # omitted (Haskell-specific; not emitted by default).
        conf = _app_state.get_config(state)
        pool = state.pool
        pool_max = conf.db_pool
        # asyncpg Pool: ``get_idle_size`` = available connections.
        pool_available = pool.get_idle_size() if pool is not None else 0
        lines = [
            f"# HELP pgrst_db_pool_max Max pool connections",
            f"# TYPE pgrst_db_pool_max gauge",
            f"pgrst_db_pool_max {pool_max}",
            f"# HELP pgrst_db_pool_available Available connections in the pool",
            f"# TYPE pgrst_db_pool_available gauge",
            f"pgrst_db_pool_available {pool_available}",
            f"# HELP pgrst_db_pool_waiting Requests waiting to acquire a pool connection",
            f"# TYPE pgrst_db_pool_waiting gauge",
            f"pgrst_db_pool_waiting 0",
            f"# HELP pgrst_db_pool_timeouts_total The total number of pool connection timeouts",
            f"# TYPE pgrst_db_pool_timeouts_total counter",
            f"pgrst_db_pool_timeouts_total {state.pool_timeouts}",
            f"# HELP pgrst_schema_cache_loads_total The total number of times the schema cache was loaded",
            f"# TYPE pgrst_schema_cache_loads_total counter",
            f'pgrst_schema_cache_loads_total{{status="SUCCESS"}} {state.schema_cache_loads_success}',
            f'pgrst_schema_cache_loads_total{{status="FAIL"}} {state.schema_cache_loads_fail}',
            f"# HELP pgrst_schema_cache_query_time_seconds The query time in seconds of the last schema cache load",
            f"# TYPE pgrst_schema_cache_query_time_seconds gauge",
            f"pgrst_schema_cache_query_time_seconds {state.schema_cache_query_time_seconds}",
            f"# HELP pgrst_jwt_cache_requests_total The total number of JWT cache lookups",
            f"# TYPE pgrst_jwt_cache_requests_total counter",
            f"pgrst_jwt_cache_requests_total 0",
            f"# HELP pgrst_jwt_cache_hits_total The total number of JWT cache hits",
            f"# TYPE pgrst_jwt_cache_hits_total counter",
            f"pgrst_jwt_cache_hits_total 0",
            f"# HELP pgrst_jwt_cache_evictions_total The total number of JWT cache evictions",
            f"# TYPE pgrst_jwt_cache_evictions_total counter",
            f"pgrst_jwt_cache_evictions_total 0",
        ]
        return PlainTextResponse("\n".join(lines) + "\n", media_type="text/plain; charset=utf-8")

    return app


__all__ = ["build_admin_app"]