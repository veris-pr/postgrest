"""OpenAPI generation — port of ``src/PostgREST/Response/OpenAPI.hs``.

Builds a Swagger 2.0 document describing the exposed tables/views and RPC
functions from the schema cache. The full Haskell module uses the ``swagger2``
library + ``insert-ordered-containers`` for byte-stable key order, and pulls in
table/column descriptions, enums, defaults, FK relationship notes, view/method
flags and proc volatility. This slice produces a **structurally valid** doc
(types/formats/required/paths/parameters/definitions) from the cached tables +
routines; byte-exact parity (descriptions, FK notes, view methods, volatility)
arrives with the full schema cache (Phase 3) and relationships (Phase 4).
"""

from __future__ import annotations

from typing import Any

from ..config import AppConfig
from ..schemacache import SchemaCache
from ..schemacache.identifiers import QualifiedIdentifier
from ..version import docs_version, pretty_version

#: Produces/consumes media list (port of ``makeMimeList``).
_MIMES = [
    "application/json",
    "application/vnd.pgrst.object+json;nulls=stripped",
    "application/vnd.pgrst.object+json",
    "text/csv",
]


def _swagger_type(coltype: str | None) -> str | None:
    """Port of ``toSwaggerType``."""
    if not coltype:
        return None
    t = coltype.lower()
    if t in ("character varying", "character", "text"):
        return "string"
    if t == "boolean":
        return "boolean"
    if t in ("smallint", "integer", "bigint"):
        return "integer"
    if t in ("numeric", "real", "double precision"):
        return "number"
    if t in ("json", "jsonb"):
        return None
    if t.endswith("[]"):
        return "array"
    return "string"


def _swagger_format(coltype: str | None) -> str:
    """Port of ``toSwaggerFormat``."""
    if not coltype:
        return ""
    t = coltype.lower()
    if t == "smallint":
        return "int32"
    if t == "integer":
        return "int32"
    if t == "bigint":
        return "int64"
    return coltype


def _property(coltype: str | None) -> dict[str, Any]:
    """One column → a swagger property (port of ``makeProperty``, slice)."""
    prop: dict[str, Any] = {}
    if not coltype:
        return {"type": "string"}
    fmt = _swagger_format(coltype)
    typ = _swagger_type(coltype)
    if typ is not None:
        prop["type"] = typ
    prop["format"] = fmt
    if coltype.endswith("[]"):
        # Array items reference the element type.
        elem = coltype[:-2]
        items: dict[str, Any] = {}
        et = _swagger_type(elem)
        if et is not None:
            items["type"] = et
        items["format"] = _swagger_format(elem)
        prop["items"] = items
    return prop


def _table_definition(table) -> dict[str, Any]:
    """Port of ``makeTableDef`` (slice: no descriptions/enums/FK notes)."""
    props: dict[str, Any] = {}
    required: list[str] = []
    for col in table.columns:
        props[col.name] = _property(col.coltype)
        if not col.nullable:
            required.append(col.name)
    defn: dict[str, Any] = {"type": "object", "properties": props}
    if required:
        defn["required"] = required
    return defn


def _standard_params() -> dict[str, Any]:
    """The shared parameter definitions (port of ``makeParamDefs``)."""
    def header_param(name: str, desc: str, enum: list[str] | None = None,
                     default: Any = None) -> dict[str, Any]:
        p: dict[str, Any] = {"name": name, "description": desc, "required": False,
                             "in": "header", "type": "string"}
        if enum:
            p["enum"] = enum
        if default is not None:
            p["default"] = default
        return p

    def query_param(name: str, desc: str) -> dict[str, Any]:
        return {"name": name, "description": desc, "required": False,
                "in": "query", "type": "string"}

    params: dict[str, Any] = {
        "preferParams": header_param("Prefer", "Preference"),
        "preferReturn": header_param("Prefer", "Preference",
                                     ["return=representation", "return=minimal", "return=none"]),
        "preferCount": header_param("Prefer", "Preference", ["count=none"]),
        "preferPost": header_param("Prefer", "Preference",
                                   ["return=representation", "return=minimal", "return=none",
                                    "resolution=ignore-duplicates", "resolution=merge-duplicates"]),
        "select": query_param("select", "Filtering Columns"),
        "on_conflict": query_param("on_conflict", "On Conflict"),
        "order": query_param("order", "Ordering"),
        "range": header_param("Range", "Limiting and Pagination"),
        "rangeUnit": header_param("Range-Unit", "Limiting and Pagination", default="items"),
        "offset": query_param("offset", "Limiting and Pagination"),
        "limit": query_param("limit", "Limiting and Pagination"),
    }
    return params


def _table_params_and_paths(table, params: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Add ``body.<t>`` + ``rowFilter.<t>.<col>`` params and return the path item."""
    tn = table.qi.name
    params[f"body.{tn}"] = {
        "name": tn, "description": tn, "required": False, "in": "body",
        "schema": {"$ref": f"#/definitions/{tn}"},
    }
    row_filters = []
    for col in table.columns:
        key = f"rowFilter.{tn}.{col.name}"
        params[key] = {"name": col.name, "required": False, "in": "query", "type": "string"}
        row_filters.append({"$ref": f"#/parameters/{key}"})

    def ref(name: str) -> dict[str, Any]:
        return {"$ref": f"#/parameters/{name}"}

    get_op = {
        "parameters": row_filters + [ref("select"), ref("order"), ref("range"),
                                     ref("rangeUnit"), ref("offset"), ref("limit"), ref("preferCount")],
        "responses": {"206": "Partial Content", "200": {"description": "OK", "schema": {
            "type": "array", "items": {"$ref": f"#/definitions/{tn}"}}}},
        "tags": [tn], "summary": None,
    }
    post_op = {"parameters": [ref(f"body.{tn}"), ref("select"), ref("preferPost")],
               "responses": {"201": "Created"}, "tags": [tn], "summary": None}
    patch_op = {"parameters": row_filters + [ref(f"body.{tn}"), ref("preferReturn")],
                "responses": {"204": "No Content"}, "tags": [tn], "summary": None}
    delete_op = {"parameters": row_filters + [ref("preferReturn")],
                 "responses": {"204": "No Content"}, "tags": [tn], "summary": None}
    path = {"get": get_op, "post": post_op, "patch": patch_op, "delete": delete_op}
    # Strip None summaries (slice has no table descriptions).
    for op in path.values():
        op.pop("summary", None)
    return params, path


def _proc_path(routine) -> dict[str, Any]:
    """Port of ``makeProcPathItem`` (slice: get+post, no volatility/descriptions)."""
    def prop(p) -> dict[str, Any]:
        return _property(p.param_type)

    args_schema = {"type": "object", "properties": {p.name: prop(p) for p in routine.params},
                   "required": [p.name for p in routine.params if p.required]}
    produces = ["application/json", "application/vnd.pgrst.object+json;nulls=stripped",
                "application/vnd.pgrst.object+json"]
    base = {"tags": [f"(rpc) {routine.qi.name}"], "produces": produces, "responses": {"200": "OK"}}
    get_op = dict(base, parameters=[
        {"name": p.name, "required": p.required, "in": "query",
         "type": _swagger_type(p.param_type) or "string", "format": _swagger_format(p.param_type)}
        for p in routine.params
    ])
    post_op = dict(base, parameters=[
        {"name": "args", "required": True, "in": "body", "schema": args_schema},
        {"$ref": "#/parameters/preferParams"},
    ])
    return {"get": get_op, "post": post_op}


def build_openapi(versions: tuple[str, str], conf: AppConfig, scache: SchemaCache) -> dict[str, Any]:
    """Port of ``postgrestSpec`` (slice) → a Swagger 2.0 dict."""
    pretty, docs = versions
    params = _standard_params()
    paths: dict[str, Any] = {
        "/": {"get": {
            "tags": ["Introspection"], "summary": "OpenAPI description (this document)",
            "produces": ["application/openapi+json", "application/json"],
            "responses": {"200": "OK"},
        }}
    }
    definitions: dict[str, Any] = {}
    for table in scache.tables.values():
        definitions[table.qi.name] = _table_definition(table)
        params, path = _table_params_and_paths(table, params)
        paths[f"/{table.qi.name}"] = path
    for routines in scache.routines.values():
        routine = routines[0]
        paths[f"/rpc/{routine.qi.name}"] = _proc_path(routine)

    doc: dict[str, Any] = {
        "swagger": "2.0",
        "info": {
            "description": "This is a dynamic API generated by PostgREST",
            "title": "PostgREST API",
            "version": pretty,
        },
        "host": f"{conf.server_host}:{conf.server_port}",
        "basePath": "/",
        "schemes": ["http"],
        "consumes": list(_MIMES),
        "produces": list(_MIMES),
        "paths": paths,
        "definitions": definitions,
        "parameters": params,
        "externalDocs": {
            "description": "PostgREST Documentation",
            "url": f"https://postgrest.org/en/{docs}/references/api.html",
        },
    }
    if conf.jwt_secret:
        doc["securityDefinitions"] = {
            "JWT": {
                "type": "apiKey", "in": "header", "name": "Authorization",
                "description": 'Add the token prepending "Bearer " (without quotes) to it',
            }
        }
        doc["security"] = [{"JWT": []}]
    return doc


__all__ = ["build_openapi"]