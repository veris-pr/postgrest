"""Query — port of ``src/PostgREST/Query.hs``.

``mainQuery`` turns the plan into a ``MainQuery`` (SQL + parameters + role) that
``MainTx`` executes. Dispatches on the plan type: ``WrappedReadPlan`` →
``main_read``; ``MutateReadPlan`` → ``main_write``; ``CallReadPlan`` →
``call_query``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..apirequest.types import ApiRequest
from ..auth.types import AuthResult
from ..config import AppConfig
from ..plan.call_plan import CallReadPlan
from ..plan.mutate_plan import MutateReadPlan
from ..plan.read_plan import WrappedReadPlan
from .call_builder import call_query
from .statements import main_read, main_write


@dataclass
class MainQuery:
    """Port of ``data MainQuery`` (slice fields)."""

    sql: str
    params: list = field(default_factory=list)
    role: str = ""  # ``mqTxVars`` → ``SET LOCAL ROLE`` (applied in ``main_tx``)
    is_write: bool = False  # True for mutations (drives response status)
    is_void: bool = False  # True for void RPC (204, no body)
    read_only: bool = False  # GET/HEAD → read-only transaction (port of SQL.Read)


def main_query(
    plan,  # WrappedReadPlan | MutateReadPlan | CallReadPlan
    conf: AppConfig,
    api_req: ApiRequest,
    auth: AuthResult,
    pre_req,  # noqa: ANN001 — ``Maybe QualifiedIdentifier``; Phase 5.
) -> MainQuery:
    """Port of ``Query.mainQuery``."""
    if isinstance(plan, MutateReadPlan):
        sql, params = main_write(plan)
        return MainQuery(sql=sql, params=params, role=auth.role, is_write=True)
    if isinstance(plan, CallReadPlan):
        params: list = []
        sql, is_void = call_query(plan, params)
        return MainQuery(sql=sql, params=params, role=auth.role, is_void=is_void,
                         read_only=api_req.method in ("GET", "HEAD"))
    # WrappedReadPlan
    prefer_count = getattr(api_req.preferences, "count", None) if api_req.preferences else None
    sql, params = main_read(plan, prefer_count=prefer_count, max_rows=conf.db_max_rows)
    return MainQuery(sql=sql, params=params, role=auth.role, is_write=False,
                     read_only=api_req.method in ("GET", "HEAD"))


__all__ = ["MainQuery", "main_query"]