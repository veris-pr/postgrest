"""In-database config — port of ``src/PostgREST/Config/Database.hs``.

When ``db-config=true``, PostgREST queries the database for ``pgrst.*`` settings
applied to the connecting role (``ALTER ROLE … SET pgrst.<key> = …``, optionally
database-specific) and runs the ``db-pre-config`` function, then overrides the
env/file config with the result (priority: in-DB > env > file > defaults).

This unblocks the upstream ``test/io/`` suite, whose ``defaultenv`` sets
``PGRST_DB_CONFIG=true`` and relies on role GUCs (e.g. ``pgrst.db_anon_role``)
set by the fixtures.
"""

from __future__ import annotations

from typing import Any

from . import AppConfig

#: The ``pgrst.``-prefixed setting names queried from the DB (port of
#: ``dbSettingsNames``). Values override the matching ``AppConfig`` field.
_DB_SETTING_KEYS = [
    "db_aggregates_enabled", "client_error_verbosity", "db_anon_role",
    "db_pre_config", "db_extra_search_path", "db_max_rows", "db_plan_enabled",
    "db_pre_request", "db_prepared_statements", "db_root_spec", "db_schemas",
    "db_timezone_enabled", "db_tx_end", "db_hoisted_tx_settings", "jwt_aud",
    "jwt_role_claim_key", "jwt_secret", "jwt_secret_is_base64",
    "jwt_cache_max_lifetime", "openapi_mode", "openapi_security_active",
    "openapi_server_proxy_uri", "server_cors_allowed_origins",
    "server_trace_header", "server_timing_enabled", "url_use_legacy_target_names",
]

_PREFIX = "pgrst."

# Fields that need comma-splitting (list[str]) / int / bool / Optional[str].
_LIST_FIELDS = {"db_schemas", "db_extra_search_path", "db_hoisted_tx_settings", "server_cors_allowed_origins"}
_INT_FIELDS = {"db_max_rows", "jwt_cache_max_lifetime"}
_BOOL_FIELDS = {
    "db_aggregates_enabled", "db_config", "db_channel_enabled", "db_plan_enabled",
    "db_pool_automatic_recovery", "db_prepared_statements", "db_timezone_enabled",
    "jwt_secret_is_base64", "openapi_security_active", "server_timing_enabled",
    "url_use_legacy_target_names",
}
_OPT_STR_FIELDS = {"db_anon_role", "db_pre_request", "db_root_spec", "db_pre_config",
                   "jwt_secret", "server_trace_header"}


def _coerce(key: str, value: str) -> Any:
    if key in _LIST_FIELDS:
        return [p.strip() for p in value.split(",") if p.strip() != ""]
    if key in _INT_FIELDS:
        try:
            return int(value)
        except ValueError:
            return None
    if key in _BOOL_FIELDS:
        return value.lower() == "true"
    if key in _OPT_STR_FIELDS:
        return value if value != "" else None
    return value


async def query_db_settings(pool, pre_config_func: str | None) -> dict[str, str]:
    """Port of ``queryDbSettings`` — read ``pgrst.*`` role GUCs + pre-config fn.

    Returns ``{key: value}`` (keys without the ``pgrst.`` prefix), with
    database-specific settings beating role-level (``ORDER BY database DESC``).
    """
    names = [_PREFIX + k for k in _DB_SETTING_KEYS]
    pre_config_union = ""
    if pre_config_func:
        pre_config_union = (
            " UNION SELECT null as database, x as k, current_setting(x, true) as v "
            f"FROM unnest($1::text[]) x JOIN {pre_config_func}() _ ON TRUE"
        )
    sql = f"""
      WITH
      role_setting AS (
        SELECT setdatabase AS database, unnest(setconfig) AS setting
        FROM pg_catalog.pg_db_role_setting
        WHERE setrole = quote_ident(CURRENT_USER)::regrole::oid
          AND setdatabase IN (0, (SELECT oid FROM pg_catalog.pg_database WHERE datname = CURRENT_CATALOG))
      ),
      kv_settings AS (
        SELECT database,
               substr(setting, 1, strpos(setting, '=') - 1) AS k,
               substr(setting, strpos(setting, '=') + 1) AS v
        FROM role_setting
        {pre_config_union}
      )
      SELECT DISTINCT ON (k) replace(k, '{_PREFIX}', '') AS key, v AS value
      FROM kv_settings
      WHERE k = ANY($1::text[]) AND v IS NOT NULL
      ORDER BY k, database DESC NULLS LAST
    """
    rows = await pool.fetch(sql, names)
    return {r["key"]: r["value"] for r in rows}


async def query_role_settings(pool) -> dict[str, dict[str, str]]:
    """Port of ``queryRoleSettings`` — per-role DB settings for roles the
    authenticator is a member of (``pg_auth_members``). Keyed by role name ->
    ``{setting_name: value}`` (excludes ``default_transaction_isolation``).

    Applied per-request by ``main_tx`` via ``set_config`` (port of
    ``PreQuery.txVarQuery`` ``roleSettingsSql``).
    """
    sql = """
      WITH
      role_setting AS (
        SELECT r.rolname, unnest(r.rolconfig) AS setting
        FROM pg_auth_members m
        JOIN pg_roles r ON r.oid = m.roleid
        WHERE member = quote_ident(current_user)::regrole::oid
      ),
      kv_settings AS (
        SELECT
          rolname,
          substr(setting, 1, strpos(setting, '=') - 1) AS key,
          substr(setting, strpos(setting, '=') + 1) AS value
        FROM role_setting
      )
      SELECT
        kv.rolname,
        coalesce(array_agg(row(kv.key, kv.value))
          FILTER (WHERE key <> 'default_transaction_isolation'), '{}') AS settings
      FROM kv_settings kv
      JOIN pg_settings ps ON ps.name = kv.key
        AND (ps.context = 'user' OR has_parameter_privilege(
          quote_ident(current_user)::regrole::oid, ps.name, 'set'))
      GROUP BY kv.rolname
    """
    out: dict[str, dict[str, str]] = {}
    for r in await pool.fetch(sql):
        out[r["rolname"]] = {kv[0]: kv[1] for kv in r["settings"]}
    return out


def apply_in_db_config(conf: AppConfig, db_settings: dict[str, str]) -> AppConfig:
    """Override ``AppConfig`` fields with the in-DB settings (in-DB > env/file)."""
    for key, value in db_settings.items():
        if not hasattr(conf, key):
            continue
        try:
            setattr(conf, key, _coerce(key, value))
        except (ValueError, TypeError):
            continue
    return conf


__all__ = ["apply_in_db_config", "query_db_settings", "query_role_settings"]