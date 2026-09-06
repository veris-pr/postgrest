# How-to: use CSV and other formats

**Task:** request responses in CSV / `text/plain`, and send CSV bodies.

Assumes [Tutorial: Read & filter](../tutorials/02-read-and-filter.md).

## Negotiate via `Accept`

```
Accept: application/json        # default
Accept: text/csv                # CSV
Accept: application/vnd.pgrst.object+json   # single object (not array)
Accept: application/vnd.pgrst.array+json   # array (default for setof)
Accept: application/openapi+json            # OpenAPI (root only)
```

```sh
curl -H "Accept: text/csv" '.../projects?select=id,name'
# id,name
# 1,Windows 7
# 2,Windows 10
```

CSV includes a header row (`id,name`) and is UTF-8.

## Single-object shape

For to-one embeds or scalar RPC results, `application/vnd.pgrst.object+json`
returns a bare object instead of a one-element array. With
`application/vnd.pgrst.object+json;nulls=stripped`, `null` fields are omitted.

## Send a CSV body

Mutations accept CSV:

```sh
curl -X POST .../projects \
  -H "Content-Type: text/csv" \
  --data-binary @rows.csv
```

Where `rows.csv` is:

```csv
name,client_id
Windows 11,1
IOS 18,2
```

The first row is the column list. PostgREST feeds it to `json_to_recordset`
after conversion.

## Send `application/x-www-form-urlencoded`

```sh
curl -X POST .../projects \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "name=Fuchsia&client_id=3"
```

RPC reads args from the form fields directly (no JSON wrapping).

## Send raw text

For a function taking a single text/bytea arg:

```sh
curl -X POST .../rpc/upper \
  -H "Content-Type: text/plain" \
  --data-binary 'hello'
```

## Select a profile

`Accept-Profile: <schema>` picks which exposed schema to read from (when
multiple are configured via `PGRST_DB_SCHEMAS`). `Content-Profile` does the
same for writes/RPC.

## Gotchas

- Content negotiation failure (unsupported `Accept`) → `406 Not Acceptable`.
- CSV has no nested types; embedded relations are JSON-encoded into the cell.
- `Content-Type` on the response includes `charset=utf-8`.