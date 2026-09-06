"""Config — port of ``src/PostgREST/Config.hs``.

``AppConfig`` is the faithful translation of Haskell's ``data AppConfig`` record
(a typed record, not OOP). The free functions ``read_app_config`` / ``to_text``
``example_config_file`` mirror ``Config.readAppConfig`` / ``Config.toText`` /
``Config.exampleConfigFile``.

Phase-1-incomplete: in-DB config (``db-config``), proxy/JSPath validation,
secret-from-DB. Env + ``.conf`` file loading is enough for the Phase 0 skeleton.
"""

from __future__ import annotations

from importlib.resources import files
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic_settings.sources import NoDecode

# ---------------------------------------------------------------------------
# AppConfig — port of ``data AppConfig`` (Config.hs).
# ---------------------------------------------------------------------------


class AppConfig(BaseSettings):
    """PostgREST configuration record.

    Field names use underscores so pydantic-settings maps them to the
    ``PGRST_<UPPER_UNDERSCORE>`` environment variables (e.g. ``db_anon_role`` →
    ``PGRST_DB_ANON_ROLE``), matching PostgREST's env convention.
    """

    model_config = SettingsConfigDict(
        env_prefix="PGRST_",
        case_sensitive=False,
        extra="ignore",
    )

    # client-error-verbosity
    client_error_verbosity: str = "verbose"
    # db-aggregates-enabled
    db_aggregates_enabled: bool = False
    # db-anon-role
    db_anon_role: str | None = None
    # db-channel
    db_channel: str = "pgrst"
    # db-channel-enabled
    db_channel_enabled: bool = True
    # db-extra-search-path
    db_extra_search_path: Annotated[list[str], NoDecode] = ["public"]
    # db-hoisted-tx-settings (Phase 1: defaultHoistedAllowList not yet mirrored)
    db_hoisted_tx_settings: Annotated[list[str], NoDecode] = []
    # db-max-rows
    db_max_rows: int | None = None
    # db-plan-enabled
    db_plan_enabled: bool = False
    # db-pool
    db_pool: int = 10
    # db-pool-acquisition-timeout
    db_pool_acquisition_timeout: int = 10
    # db-pool-max-lifetime
    db_pool_max_lifetime: int = 1800
    # db-pool-max-idletime
    db_pool_max_idletime: int = 30
    # db-pool-automatic-recovery
    db_pool_automatic_recovery: bool = True
    # db-pre-request (QualifiedIdentifier — string for now)
    db_pre_request: str | None = None
    # db-prepared-statements
    db_prepared_statements: bool = True
    # db-root-spec
    db_root_spec: str | None = None
    # db-schemas
    db_schemas: Annotated[list[str], NoDecode] = ["public"]
    # db-config
    db_config: bool = True
    # db-pre-config
    db_pre_config: str | None = None
    # db-timezone-enabled
    db_timezone_enabled: bool = True
    # db-tx-end
    db_tx_end: str = "commit"
    # db-uri
    db_uri: str = "postgresql://"
    # jwt-aud
    jwt_aud: str = ""
    # jwt-role-claim-key (JSPath — string for now)
    jwt_role_claim_key: str = ".role"
    # jwt-secret
    jwt_secret: str | None = None
    # jwt-secret-is-base64
    jwt_secret_is_base64: bool = False
    # jwt-cache-max-entries
    jwt_cache_max_entries: int = 1000
    # Per-role DB settings (pg_db_role_setting for roles the authenticator can
    # impersonate) — loaded at startup by ``query_role_settings`` and applied
    # per-request via ``set_config`` (port of ``configRoleSettings``).
    role_settings: dict[str, dict[str, str]] = {}
    # log-level
    log_level: str = "error"
    # log-query
    log_query: bool = False
    # openapi-mode
    openapi_mode: str = "follow-privileges"
    # openapi-security-active
    openapi_security_active: bool = False
    # openapi-server-proxy-uri
    openapi_server_proxy_uri: str = ""
    # server-cors-allowed-origins
    server_cors_allowed_origins: Annotated[list[str], NoDecode] = []
    # server-host
    server_host: str = "!4"
    # server-port
    server_port: int = 3000
    # server-trace-header
    server_trace_header: str | None = None
    # server-timing-enabled
    server_timing_enabled: bool = False
    # server-unix-socket
    server_unix_socket: str | None = None
    # server-unix-socket-mode
    server_unix_socket_mode: str = "660"
    # url-use-legacy-target-names
    url_use_legacy_target_names: bool = True
    # admin-server-host (defaults to server-host — resolved in _finalize)
    admin_server_host: str | None = None
    # admin-server-port (Nothing → disabled)
    admin_server_port: int | None = None
    # admin-server-unix-socket
    admin_server_unix_socket: str | None = None
    # admin-server-unix-socket-mode
    admin_server_unix_socket_mode: str = "660"

    # --- list fields arrive as comma-separated strings from env/file --------
    @field_validator("admin_server_port", "server_port", mode="before")
    @classmethod
    def _empty_port_to_none(cls, v: object) -> object:
        # ``PGRST_ADMIN_SERVER_PORT=""`` should disable the admin server (None),
        # not error on int coercion.
        return None if v in ("", None) else v

    @field_validator(
        "db_extra_search_path",
        "db_hoisted_tx_settings",
        "db_schemas",
        "server_cors_allowed_origins",
        mode="before",
    )
    @classmethod
    def _split_comma(cls, v: Any) -> Any:
        if isinstance(v, str):
            parts = [p.strip() for p in v.split(",")]
            return [p for p in parts if p != ""]
        return v

    @model_validator(mode="after")
    def _finalize(self) -> "AppConfig":
        # admin-server-host aliases server-host when not explicitly set
        # (Haskell: ``optWithAlias admin-server-host server-host``).
        if self.admin_server_host is None:
            object.__setattr__(self, "admin_server_host", self.server_host)
        return self

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: Any,
        env_settings: Any,
        dotenv_settings: Any,
        file_secret_settings: Any,
    ) -> tuple[Any, ...]:
        # Precedence: env > file (passed as init kwargs) > defaults.
        # (In-DB config, which sits above env, is Phase 1.)
        return (env_settings, init_settings)


# ---------------------------------------------------------------------------
# .conf file parser — minimal port of configurator-pg syntax.
# ---------------------------------------------------------------------------


def _parse_conf_file(path: str) -> dict[str, str]:
    """Parse a PostgREST ``.conf`` file into ``{field_name: raw_value}``.

    Handles ``key = "value"`` / ``key = 123`` / ``key = true`` and ``#`` / ``##``
    comments. Keys are mapped from dashed config names to underscored field
    names (``db-anon-role`` → ``db_anon_role``).
    """
    out: dict[str, str] = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if "=" not in stripped:
                continue
            key, _, val = stripped.partition("=")
            key = key.strip().replace("-", "_")
            val = val.strip()
            if len(val) >= 2 and val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            out[key] = val
    return out


# ---------------------------------------------------------------------------
# Free functions — ports of Config.readAppConfig / Config.toText / example.
# ---------------------------------------------------------------------------


def read_app_config(path: str | None = None) -> AppConfig:
    """Port of ``Config.readAppConfig`` (env + file; in-DB config is Phase 1).

    Precedence: env (``PGRST_*``) > ``.conf`` file (if ``path`` given) > defaults.
    Raises ``ConfigError`` on invalid values (restricted schemas, bad verbosity).
    """
    file_overrides = _parse_conf_file(path) if path else {}
    conf = AppConfig(**file_overrides)
    validate_config(conf)
    return conf


class ConfigError(Exception):
    """A fatal config-validation error (port of the ``fail`` calls in Config.hs)."""


_RESTRICTED_SCHEMAS = ("pg_catalog", "information_schema")

import re as _re
import base64 as _base64

_URI_RE = _re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]*$")


def _is_uri(s: str) -> bool:
    """Approximate ``Network.URI.isURI`` — a valid absolute URI (valid chars +
    valid %-encoding). Used for the ``jwt-aud`` URI validation."""
    if not _URI_RE.match(s):
        return False
    return not _re.search(r"%(?![0-9A-Fa-f]{2})", s)



def validate_config(conf: AppConfig) -> None:
    """Port of the ``fail`` validations in ``Config.hs`` (db-schemas, verbosity)."""
    for schema in conf.db_schemas:
        if schema in _RESTRICTED_SCHEMAS:
            raise ConfigError(f"db-schemas does not allow schema: '{schema}'")
    if conf.client_error_verbosity not in ("minimal", "verbose"):
        raise ConfigError("Invalid client-error-verbosity. Check your configuration.")
    # jwt-aud: if it contains ':' it must be a valid URI (port of ``optStringOrURI``).
    if conf.jwt_aud and ":" in conf.jwt_aud and not _is_uri(conf.jwt_aud):
        raise ConfigError("jwt-aud should be a string or a valid URI")
    # jwt-secret: HS symmetric secret must be >= 32 bytes (JWK sets start with '{' and
    # skip the length check). Port of ``parseSecret``.
    if conf.jwt_secret and not conf.jwt_secret.lstrip().startswith("{"):
        try:
            raw = _base64.b64decode(conf.jwt_secret) if conf.jwt_secret_is_base64 else conf.jwt_secret.encode()
        except Exception:
            raw = conf.jwt_secret.encode()
        if len(raw) < 32:
            raise ConfigError("The JWT secret must be at least 32 characters long.")


def example_config_file() -> str:
    """Port of ``Config.exampleConfigFile`` — byte-exact example config text."""
    return files(__package__).joinpath("example.conf").read_text(encoding="utf-8")


def _q(value: str) -> str:
    """``q`` helper from ``toText`` — wrap in double quotes."""
    return f'"{value}"'


def _b(value: bool) -> str:
    """``T.toLower . show`` for bools."""
    return "true" if value else "false"


def _opt_str(value: str | None) -> str:
    return _q(value if value is not None else "")


def _opt_int(value: int | None) -> str:
    # ``maybe "\"\"" show`` — Nothing → ``""``, Just n → bare number
    return _q("") if value is None else str(value)


def to_text(conf: AppConfig) -> str:
    """Port of ``Config.toText`` — emit config in the canonical 44-key order."""
    lines: list[str] = []
    add = lines.append

    add(f"client-error-verbosity = {_q(conf.client_error_verbosity)}")
    add(f"db-aggregates-enabled = {_b(conf.db_aggregates_enabled)}")
    add(f"db-anon-role = {_opt_str(conf.db_anon_role)}")
    add(f"db-channel = {_q(conf.db_channel)}")
    add(f"db-channel-enabled = {_b(conf.db_channel_enabled)}")
    add(f"db-extra-search-path = {_q(','.join(conf.db_extra_search_path))}")
    add(f"db-hoisted-tx-settings = {_q(','.join(conf.db_hoisted_tx_settings))}")
    add(f"db-max-rows = {_opt_int(conf.db_max_rows)}")
    add(f"db-plan-enabled = {_b(conf.db_plan_enabled)}")
    add(f"db-pool = {conf.db_pool}")
    add(f"db-pool-acquisition-timeout = {conf.db_pool_acquisition_timeout}")
    add(f"db-pool-max-lifetime = {conf.db_pool_max_lifetime}")
    add(f"db-pool-max-idletime = {conf.db_pool_max_idletime}")
    add(f"db-pool-automatic-recovery = {_b(conf.db_pool_automatic_recovery)}")
    add(f"db-pre-request = {_opt_str(conf.db_pre_request)}")
    add(f"db-prepared-statements = {_b(conf.db_prepared_statements)}")
    add(f"db-root-spec = {_opt_str(conf.db_root_spec)}")
    add(f"db-schemas = {_q(','.join(conf.db_schemas))}")
    add(f"db-config = {_b(conf.db_config)}")
    add(f"db-pre-config = {_opt_str(conf.db_pre_config)}")
    add(f"db-timezone-enabled = {_b(conf.db_timezone_enabled)}")
    add(f"db-tx-end = {_q(conf.db_tx_end)}")
    add(f"db-uri = {_q(conf.db_uri)}")
    add(f"jwt-aud = {_q(conf.jwt_aud)}")
    add(f"jwt-role-claim-key = {_q(conf.jwt_role_claim_key)}")
    add(f"jwt-secret = {_opt_str(conf.jwt_secret)}")
    add(f"jwt-secret-is-base64 = {_b(conf.jwt_secret_is_base64)}")
    add(f"jwt-cache-max-entries = {conf.jwt_cache_max_entries}")
    add(f"log-level = {_q(conf.log_level)}")
    add(f"log-query = {_b(conf.log_query)}")
    add(f"openapi-mode = {_q(conf.openapi_mode)}")
    add(f"openapi-security-active = {_b(conf.openapi_security_active)}")
    add(f"openapi-server-proxy-uri = {_q(conf.openapi_server_proxy_uri)}")
    add(
        "server-cors-allowed-origins = "
        + _q(",".join(conf.server_cors_allowed_origins))
    )
    add(f"server-host = {_q(conf.server_host)}")
    add(f"server-port = {conf.server_port}")
    add(f"server-trace-header = {_opt_str(conf.server_trace_header)}")
    add(f"server-timing-enabled = {_b(conf.server_timing_enabled)}")
    add(f"server-unix-socket = {_opt_str(conf.server_unix_socket)}")
    add(f"server-unix-socket-mode = {_q(conf.server_unix_socket_mode)}")
    add(f"url-use-legacy-target-names = {_b(conf.url_use_legacy_target_names)}")
    add(f"admin-server-host = {_q(conf.admin_server_host or conf.server_host)}")
    add(f"admin-server-port = {_opt_int(conf.admin_server_port)}")
    add(f"admin-server-unix-socket = {_opt_str(conf.admin_server_unix_socket)}")
    add(
        "admin-server-unix-socket-mode = "
        + _q(conf.admin_server_unix_socket_mode)
    )

    return "\n".join(lines) + "\n"


__all__ = [
    "AppConfig",
    "example_config_file",
    "read_app_config",
    "to_text",
    "validate_config",
    "ConfigError",
]