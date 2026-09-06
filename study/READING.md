# READING — the curriculum

Paced against the phases in [`PLAN.md`](PLAN.md). Not a syllabus to complete
before starting; a set of slices to pull just ahead of the study.

## How to use this

**Study first, read just ahead.** Open a level when its phase starts, not before.
Each module's `TOREAD.md` cuts these levels into per-stage slices so nobody
front-loads three textbooks.

**One anchor, then support.** Each level names a single anchor you actually
*finish*. Everything else is support: consult it, don't complete it.

**Checkpoints are honest.** "You can explain X unaided" means without the tab
open. If you can't, the checkpoint is red — cheaper to catch here than in a
module gate three phases later.

**Levels 0 and 1 are the real gate.** You cannot study what you cannot read, and
PostgREST is a thin shell over PostgreSQL semantics. Do those two properly and
most of the rest is paced comfortably.

---

## Map

| Level | Theme | Anchor | Paced with |
|---|---|---|---|
| 0 | Reading Haskell | Hutton, *Programming in Haskell* — ch. 1–10 | before Phase 1 |
| 1 | PostgreSQL as a programmable surface | PostgreSQL manual — parts V, VII, II | Phases 2, 6 |
| 2 | HTTP as a contract | RFC 9110 | Phases 1, 7 |
| 3 | Parsing a DSL | Nystrom, *Crafting Interpreters* — parts I–II | Phase 3 |
| 4 | SQL generation & injection safety | OWASP SQL Injection Prevention Cheat Sheet | Phase 5 |
| 5 | JWT and claim-based auth | RFC 7519 + RFC 7515 | Phase 8 |
| 6 | Testing culture | Hughes, *Testing the Hard Stuff and Staying Sane* | Phase 0, then continuous |
| 7 | Observability | Prometheus exposition-format docs | Phase 11 |
| 8 | Reading big codebases & contributing | Spinellis, *Code Reading* | Phases 1 and 12 |
| ∥ | PostgREST itself | postgrest.org + this repo's `DEVELOPMENT.md` | continuous |

---

## Level 0 — Reading Haskell

**Goal.** Read `src/PostgREST/*.hs` fluently. Not write it — read it, at speed,
for 12,000 lines. This is the largest single investment in the curriculum and it
pays back in every phase.

**Anchor.** Graham Hutton, *Programming in Haskell* (2nd ed.), chapters 1–10.
Chapters 1–8 give you the base; 9–10 matter because PostgREST leans on
higher-order functions and type classes throughout. You can stop before the
reasoning-about-programs material.

**Course.** CIS 194 *Introduction to Haskell* (University of Pennsylvania, Brent
Yorgey) — public notes and homework. Weeks 1–8. **Do the exercises.** Reading
fluency comes from having written a little, and this is the cheapest way to get
it.

**Support.** Miran Lipovača, *Learn You a Haskell for Great Good!* (free online)
as a syntax lookup. Bryan O'Sullivan, John Goerzen & Don Stewart, *Real World
Haskell* (free online) — dated in its libraries, but the chapters on typeclasses
and monads are still among the clearest.

**The idioms this codebase specifically uses.** Once the basics land, these are
the constructs that will otherwise stall you:

- **Monad transformers** (`ExceptT`, `WriterT`) — the error and auth-role
  plumbing. Stephen Diehl, *What I Wish I Knew When Learning Haskell*, has the
  most direct treatment.
- **Lenses** (`^?`, `preview`, `key`) — appear in `Auth.hs` and `Config.hs` for
  JSON traversal. Chris Penner, *Optics By Example* — early chapters only;
  PostgREST's usage is shallow.
- **Parser combinators** — `QueryParams.hs`. Mark Karpov's *megaparsec* tutorial.
- **`Data.Text` and `ByteString`** — the string-type distinction is load-bearing
  for byte-parity questions. The `text` and `bytestring` package documentation.

**Checkpoint.** Open `src/PostgREST/Error/Types.hs` and, unaided:
- enumerate the `Error` constructors and what each carries;
- explain what `Either Error a` does to control flow;
- read a `do` block in `MainTx.hs` and say what sequences and what
  short-circuits;
- open `Plan/Types.hs` and explain `CoercibleField` from the type alone.

---

## Level 1 — PostgreSQL as a programmable surface

**Goal.** Almost every "PostgREST feature" is a PostgreSQL feature wearing a URL.
The depth of your Postgres knowledge sets the ceiling on this whole study.

**Anchor.** The PostgreSQL manual, three parts, in this order:
**Part VII (Internals) → System Catalogs** — this is literally what
`SchemaCache.hs` queries; **Part V (Server Programming)** — functions,
volatility, and the RPC semantics; **Part II (SQL Language)** — row security
policies, `SET`/`set_config`, and `LATERAL` + `json_agg`, which are exactly the
shape resource embedding compiles to.

**Course.** CMU 15-445/645 *Introduction to Database Systems* (Andy Pavlo) —
public lectures. You want query execution, joins, and indexing; the storage
lectures are out of scope here. CMU 15-721 *Advanced Database Systems* if you
want the deeper cut later.

**Support.** Hironobu Suzuki, *The Internals of PostgreSQL* (free online) — the
system-catalog and query-processing chapters. Bruce Momjian's public presentation
archive for focused topics (MVCC, roles, `search_path`).

**Deeper, optional.** Alex Petrov, *Database Internals*. Joe Hellerstein, Michael
Stonebraker & James Hamilton, *Architecture of a Database System* — the classic
survey paper, if you want the shape of the whole field in one sitting.

**Checkpoint.** Unaided:
- write SQL listing every foreign key between two schemas from `pg_catalog`;
- explain what `SET LOCAL role` does inside a transaction and why an API server
  would prefer it to connecting as the end user;
- explain how a row-security policy reads `request.jwt.claims`;
- explain why `LATERAL` + `json_agg` is the natural compilation target for
  nested API responses.

---

## Level 2 — HTTP as a contract

**Goal.** PostgREST makes exact promises about status, headers, ranges, and
negotiation. Phase 7 is predicting those promises.

**Anchor.** RFC 9110 *HTTP Semantics*. Read §8 (representations, content
negotiation), §14 (range requests — this is `RangeQuery.hs`), §15 (status codes).
Skim the rest.

**Support.** RFC 7240 for the `Prefer` header — PostgREST's `Prefer` handling is
one of its most distinctive surfaces. RFC 9111 *HTTP Caching* for
`Cache/Sieve.hs`. RFC 9457 *Problem Details for HTTP APIs* — PostgREST does
**not** use it, and knowing what it standardizes tells you what PostgREST chose
instead, which is what the error explanation doc needs to say.

**Support.** Leonard Richardson & Mike Amundsen, *RESTful Web APIs* for
vocabulary. Roy T. Fielding's 2000 dissertation, chapter 5, for the constraint
set the project is named after.

**Checkpoint.** Unaided: when does PostgREST return 206 vs 200 vs 416; what
`Prefer: return=representation` changes about both the response *and* the SQL;
why `Content-Location` appears on some responses.

---

## Level 3 — Parsing a DSL

**Goal.** `ApiRequest/QueryParams.hs` is 864 lines of hand-written parser for a
real grammar with real precedence. Phase 3 is reading it.

**Anchor.** Robert Nystrom, *Crafting Interpreters* (free online) — Part I and
the parsing chapters of Part II. Scanning, recursive descent, precedence. Stop
before the bytecode VM.

**Support.** Mark Karpov's *megaparsec* tutorial — one combinator tutorial makes
the Haskell parser legible in an afternoon. Terence Parr, *Language
Implementation Patterns*, if you want the catalogue of parsing shapes.

**Checkpoint.** Unaided: draw the grammar of a `select=` value including embedded
resources, hints, aliases, casts, and spreads; then explain where precedence
matters in `or=(a.eq.1,and(b.eq.2,c.eq.3))`.

---

## Level 4 — SQL generation & injection safety

**Goal.** `SqlFragment.hs` is where a mistake would be a CVE, and understanding
*why* its design is safe is the most transferable thing in this study.

**Anchor.** OWASP *SQL Injection Prevention Cheat Sheet*, read alongside the
PostgreSQL manual on `quote_ident`, `quote_literal`, and `format()`. The whole
design rests on one distinction: **values are parameters, identifiers are
escaped**, and the two are never interchangeable.

**Support.** The PostgreSQL frontend/backend protocol documentation on extended
query and bind parameters — so you know what actually goes over the wire. OWASP's
*Web Security Testing Guide*, injection sections, for the attacker's view.

**Checkpoint.** Unaided: explain why identifiers cannot be parameterized and what
must happen instead; explain why an allowlist regex is not an acceptable
substitute for `escapeIdent`; name three properties `escapeIdent` must satisfy.

---

## Level 5 — JWT and claim-based auth

**Goal.** Phase 8. Small surface, high stakes.

**Anchor.** RFC 7519 *JSON Web Token* and RFC 7515 *JSON Web Signature*. Both are
short; read them fully. Then RFC 7517 *JSON Web Key* and RFC 7518 *JSON Web
Algorithms* as references.

**Support.** OWASP *JSON Web Token Cheat Sheet* — the attack list (algorithm
confusion, `alg: none`, key confusion, missing audience validation) maps directly
onto the probes in Phase 8. Auth0 / Sebastián Peyrott, *The JWT Handbook* (free)
for a gentler first pass.

**Checkpoint.** Unaided: describe the `alg: none` and RS256/HS256 confusion
attacks, and point at the line in `Auth/Jwt.hs` that defends against each;
explain what a JSPath `role_claim_key` buys over a fixed `.role`; state the
condition under which the JWT cache must be invalidated.

---

## Level 6 — Testing culture

**Goal.** The probe harness is Phase 0 because the verification model is the
spine of the method. This level is about *why* differential and property-based
approaches beat example-based ones for a system like this.

**Anchor.** John Hughes, *Testing the Hard Stuff and Staying Sane* (Strange Loop
2014) — the case for property-based testing, made with real bugs found in real
systems. Watch it before Phase 0.

**Support.** Fred Hebert, *Property-Based Testing with PropEr, Erlang, and
Elixir* — language-mismatched, but the best written treatment of *choosing*
properties, which is the hard part. Hypothesis documentation for the Python-side
mechanics.

**Primary text.** This repository's own [`test/io/`](../test/io/) (black-box,
process-level) and [`test/spec/`](../test/spec/) (~15,000 LOC, HTTP-level against
a real database). `test/spec/` is worth reading as *prose*: the assertions state
PostgREST's intent more plainly than the implementation does, and Phase 3 onward
will send you back to it repeatedly.

**Checkpoint.** Unaided: explain why a normalization bug in a differential
harness is more dangerous than a bug in the thing under test; explain what
`ORACLE-DISAGREEMENT` means and why it is not a failure; state three properties
you could assert about the query-string parser without knowing its
implementation.

---

## Level 7 — Observability

**Goal.** Phase 11. Thin reading, because the primary text is in the repo.

**Anchor.** Prometheus documentation on the exposition format and metric types —
the counter/gauge/histogram distinction is asserted by the io tests.

**Primary text.** `src/PostgREST/Observation.hs`. It is the event vocabulary that
logging and metrics both render, it is the most interesting design decision in
this part of the codebase, and it is documented nowhere else.

**Support.** The Apache HTTP Server documentation on the Common/Combined Log
Format, which `Logger/Apache.hs` reproduces. Charity Majors, Liz Fong-Jones &
George Miranda, *Observability Engineering*, for the wider framing — optional.

**Checkpoint.** Unaided: explain why `Observation.hs` exists as a separate module
rather than logging inline, and what that design buys.

---

## Level 8 — Reading big codebases, and contributing

**Goal.** 12,000 lines of unfamiliar Haskell is a *reading* problem before it is
a Haskell problem. Worth a little deliberate technique.

**Anchor.** Diomidis Spinellis, *Code Reading: The Open Source Perspective* —
dated in its examples, unmatched in its subject. The chapters on reading
large systems and on using tools to navigate them are the relevant ones.

**Support.** Michael Feathers, *Working Effectively with Legacy Code* — for the
sensemaking techniques (characterization tests, seams), which map neatly onto
what the probe harness does. Adam Tornhill, *Your Code as a Crime Scene*, for the
"read the history, not just the code" habit — `git log -p` on a module you're
about to study is consistently high-yield.

**For Phase 12.** This repository's [`CONTRIBUTING.md`](../CONTRIBUTING.md) and
[`DEVELOPMENT.md`](../DEVELOPMENT.md) (34 KB — the real onboarding document).
Read the merged pull requests that touched your module before you open one.

**Checkpoint.** You can find every call site of a Haskell function across the
codebase, reconstruct why a module looks the way it does from its git history,
and state this project's contribution process from memory.

---

## ∥ Parallel track — PostgREST itself

Read continuously, in small amounts.

- **postgrest.org documentation** — the user-facing contract. When it and the
  Haskell disagree, the Haskell wins and the docs get an issue. Finding those is
  a genuine contribution from Phase 2 onward.
- **[`DEVELOPMENT.md`](../DEVELOPMENT.md)** and
  [`CONTRIBUTING.md`](../CONTRIBUTING.md) in this repo.
- **[`CHANGELOG.md`](../CHANGELOG.md)** — 79 KB of behavioural history. When you
  cannot explain why something is weird, the answer is usually in here.
- **Merged pull requests upstream** — the review threads are where design
  reasoning lives. Reading three or four PRs against a module before studying it
  is the highest-yield hour in this curriculum.
- **The PostgREST blog and release notes** for the reasoning behind large
  changes.
- **Ecosystem context.** Joe Nelson (begriffs) wrote the early posts introducing
  the PostgREST approach — *exact titles uncertain; search by author*.

---

## How TODO and TOREAD refine this

This file is the map. Each module cuts its own slice:

- `modules/<module>/TOREAD.md` — what to read *before each stage*, mixing levels
  from this file, the project's own guides, the exact `.hs` files, and **your own
  earlier explanation docs**. That last one is the compounding loop: the doc you
  write in Phase 2 is required reading in Phase 5.
- `modules/<module>/PREREQUISITES.md` — the gate *before* the module's work
  begins. Each box points back to the level here that teaches it.

---

## Citation index

Every resource above, one line each, so you can find exact editions yourself.
Tags: **(T)** textbook · **(C)** course · **(P)** paper · **(D)** docs ·
**(B)** blog/talk · **(X)** exercises.

- Adam Tornhill — *Your Code as a Crime Scene* **(T)**
- Alex Petrov — *Database Internals* **(T)**
- Andy Pavlo — *CMU 15-445/645: Introduction to Database Systems* **(C)**
- Andy Pavlo — *CMU 15-721: Advanced Database Systems* **(C)**
- Apache Software Foundation — *HTTP Server: Log Files (Common/Combined Log Format)* **(D)**
- Auth0 / Sebastián Peyrott — *The JWT Handbook* **(T)**
- Brent Yorgey — *CIS 194: Introduction to Haskell* (University of Pennsylvania) **(C)(X)**
- Bruce Momjian — *PostgreSQL presentation archive* (momjian.us) **(B)**
- Bryan O'Sullivan, John Goerzen & Don Stewart — *Real World Haskell* **(T)**
- Charity Majors, Liz Fong-Jones & George Miranda — *Observability Engineering* **(T)**
- Chris Penner — *Optics By Example* **(T)**
- Diomidis Spinellis — *Code Reading: The Open Source Perspective* **(T)**
- Fred Hebert — *Property-Based Testing with PropEr, Erlang, and Elixir* **(T)**
- Graham Hutton — *Programming in Haskell*, 2nd ed. **(T)**
- Hironobu Suzuki — *The Internals of PostgreSQL* **(T)**
- Hypothesis — *Hypothesis documentation* **(D)**
- IETF — RFC 7240 *Prefer Header for HTTP* **(D)**
- IETF — RFC 7515 *JSON Web Signature (JWS)* **(D)**
- IETF — RFC 7517 *JSON Web Key (JWK)* **(D)**
- IETF — RFC 7518 *JSON Web Algorithms (JWA)* **(D)**
- IETF — RFC 7519 *JSON Web Token (JWT)* **(D)**
- IETF — RFC 9110 *HTTP Semantics* **(D)**
- IETF — RFC 9111 *HTTP Caching* **(D)**
- IETF — RFC 9457 *Problem Details for HTTP APIs* **(D)**
- Joe Hellerstein, Michael Stonebraker & James Hamilton — *Architecture of a Database System* **(P)**
- Joe Nelson (begriffs) — early PostgREST introduction posts *(exact titles uncertain — search by author)* **(B)**
- John Hughes — *Testing the Hard Stuff and Staying Sane* (Strange Loop 2014) **(B)**
- Leonard Richardson & Mike Amundsen — *RESTful Web APIs* **(T)**
- Mark Karpov — *megaparsec tutorial* **(D)(X)**
- Michael Feathers — *Working Effectively with Legacy Code* **(T)**
- Miran Lipovača — *Learn You a Haskell for Great Good!* **(T)**
- OWASP — *SQL Injection Prevention Cheat Sheet* **(D)**
- OWASP — *JSON Web Token Cheat Sheet* **(D)**
- OWASP — *Web Security Testing Guide* (injection sections) **(D)**
- PostgREST — *Official documentation* (postgrest.org) **(D)**
- PostgREST — *This repository's `DEVELOPMENT.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `test/spec/`, `test/io/`* **(D)**
- PostgreSQL Global Development Group — *PostgreSQL manual*, parts II, V, VII **(D)**
- PostgreSQL Global Development Group — *Frontend/Backend Protocol* documentation **(D)**
- Prometheus — *Exposition formats & metric types documentation* **(D)**
- Robert Nystrom — *Crafting Interpreters* **(T)(X)**
- Roy T. Fielding — *Architectural Styles and the Design of Network-based Software Architectures* (2000 dissertation), ch. 5 **(P)**
- Stephen Diehl — *What I Wish I Knew When Learning Haskell* **(B)**
- Terence Parr — *Language Implementation Patterns* **(T)**
- Haskell community — *`text` and `bytestring` package documentation* **(D)**
