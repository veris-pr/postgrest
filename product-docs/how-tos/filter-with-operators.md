# How-to: filter with operators

**Task:** filter rows in a GET request using the full operator set.

This is a *how-to* — assumes you know the basics
([Tutorial: Read & filter](../tutorials/02-read-and-filter.md)). For the
authoritative list see [Reference: Filter operators](../reference/filter-operators.md).

## The shape

```
?<column>=<op>.<value>            # single
?<column>=not.<op>.<value>         # negated
?<col>=<op>.<val>&<col2>=<op>.<v> # AND (multiple params)
?and=(<a>,<b>)  ?or=(<a>,<b>)     # nested logic
```

Value is URL-decoded. Lists use `(v1,v2,...)`. Strings with special chars:
URL-encode, or double-quote (`name=eq."has space"`).

## Comparison (quant operators)

```
id=eq.1     id=neq.1      (use not.eq for negation where needed)
id=gt.2     id=gte.2      id=lt.5      id=lte.5
name=like.Win*    name=ilike.win*     # * and _ are wildcards
name=match.^Win   name=imatch.^win    # regex
```

Quantifiers: `=any.(1,2)` (`= ANY`), `=all.(1,2)` (`= ALL`).

## Set / membership

```
id=in.(1,3,5)        id=notin.(2,4)
tags=cs.["a","b"]    # contains  @>
tags=cd.["a"]        # contained <@
tags=ov.[1,2]        # overlap   &&
```

## NULL / boolean

```
client_id=is.null
client_id=not.is.null
deleted=is.true     deleted=is.false     deleted=is.unknown
```

## Range types

```
r=sl.(10,20)   # strictly left   <<
r=sr.(10,20)   # strictly right  >>
r=ov.(10,20)   # overlap         &&
r=nxr.(10,20)  # not extends right &<
r=nxl.(10,20)  # not extends left  &>
r=adj.(10,20)  # adjacent         -|-
```

## Full-text search

```
body=fts.fast:fox      # to_tsquery (use the config prefix)
body=plfts.the brown fox   # plainto_tsquery
body=phfts.brown fox      # phraseto_tsquery (word order matters)
body=wfts.brown + fox     # websearch_to_tsquery (operators)
```

Optional `&language=<cfg>` selects the text-search config; `&weight=<w>` sets
the column weight.

## Negate any operator

Prefix with `not.`:

```
id=not.in.(1,2)
client_id=not.is.null
name=not.like.Win*
```

## Combine with logic

```
?and=(id.gt.1,id.lt.4)
?or=(id.eq.1,id.eq.5)
?or=(id.eq.1,client_id.not.is.null)
```

Nest freely: `?or=(and.(a,b),c)`.

## Gotchas

- `*` and `_` are wildcards for `like`/`ilike`. For a literal `*` use `like.Win\*`
  (backslash-escape) or `eq.Win*`.
- Empty-string filter: `name=eq.` (empty value).
- Comparisons are type-cast to the column's Postgres type — you don't quote
  numbers or booleans.