# Documentation tree

One Diátaxis tree per module. The four quadrants answer four different
questions, and mixing them is the most common way technical docs go bad:

| Quadrant | Serves | Written when |
|---|---|---|
| `tutorials/` | someone learning | after the module stabilises |
| `how-to/` | someone with a task | after you re-derive a procedure twice |
| `reference/` | someone looking one thing up | same commit as the behaviour |
| `explanation/` | someone who wants to understand | while reading the source |

Two house rules apply across every tree.

1. **Every explanation doc ends with an `In PostgREST` section** — links to the
   real source, what the port reproduces faithfully, what it simplifies, and
   what upstream does that the port does not. Absence is a decision, never an
   oversight, and this is where the decision is recorded.
2. **Catalog references are scope ledgers.** Every item in the domain gets a
   row with a status: `supported`, `planned (phase N)`, or `out of scope`. A
   silent omission reads as completeness, which is the one thing docs must
   never lie about.

| Module | Covers | Phase |
|---|---|---|
| [`probe`](probe/README.md) | The verification harness | 0 |
| [`pipeline`](pipeline/README.md) | Pipeline | 1 |
| [`schemacache`](schemacache/README.md) | Schema cache | 2 |
| [`apirequest`](apirequest/README.md) | ApiRequest | 3 |
| [`plan`](plan/README.md) | Plan | 4 |
| [`query`](query/README.md) | Query | 5 |
| [`maintx`](maintx/README.md) | MainTx | 6 |
| [`response`](response/README.md) | Response | 7 |
| [`error`](error/README.md) | Error | 7 |
| [`auth`](auth/README.md) | Auth | 8 |
| [`config`](config/README.md) | Config & CLI | 9 |
| [`runtime`](runtime/README.md) | Runtime | 10 |
| [`observability`](observability/README.md) | Observability | 11 |
