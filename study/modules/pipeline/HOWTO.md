# HOWTO — study the pipeline

Phase 1. The goal is a frame, not depth. You should finish able to narrate a
request end to end and to say *which stage* handles any given concern.

---

## 1. Predict the rejection points — before opening anything

Ten requests. For each, write down which stage rejects it and with what status:

```
GET /nonexistent_table
GET /projects?select=)))
GET /projects?id=eq.abc          (id is an integer)
GET /projects                    with Authorization: Bearer garbage
GET /projects?select=clients(x)  (no such relationship)
POST /projects                   with a malformed JSON body
GET /projects                    with Accept: application/xml
GET /projects?limit=notanumber
DELETE /projects                 with no filter
GET /rpc/nonexistent_function
```

Commit these predictions. You will get several wrong, and the wrong ones are your
reading list.

**Verify:** `probe run --phase 1`.

**Gotcha:** "which stage" is the interesting half of the prediction — more so
than the status code. Two requests can both return 400 from entirely different
stages.

---

## 2. Read `App.hs` top to bottom, once, without descending

Whole file. Do not open any module it imports. When you hit a call you do not
understand, write the question down and keep going.

**Verify:** you can list, in order, the stages between "request arrives" and
"response leaves".

**Gotcha:** roughly half the file is process lifecycle, not request handling. Do
not conflate them — mark where one ends and the other begins.

---

## 3. Read only the type signatures of each stage

`userApiRequest`, `actionPlan`, `mainQuery`, `mainTx`, `actionResponse`. The
signature, not the body. For each, answer: what goes in, what comes out, can it
fail, and can it do I/O?

That last question is answerable from the type alone (`Either` vs `IO` vs a
transformer stack), and it tells you where the impure boundary sits — which is
most of the architecture.

**Verify:** you can state which stages are pure functions. There are more than
you expect, and that is the single most important structural fact about
PostgREST.

---

## 4. Trace one real request through the stages

```bash
docker compose -f compose.yaml -f compose.dev.yaml exec dev python -m probe trace 'GET /projects?id=eq.1'
```

Match what you see — the SQL, the headers — to the stage that produced it. Then
do the same for `OPTIONS /projects`, which takes the `NoDb` path and never
reaches the database.

**Verify:** you can point at each response header and name the stage that set it.

**Gotcha:** more statements are emitted than you expect — role setting and GUCs
before the query. You are not studying those until Phase 6; just notice they are
there, and notice how many.

---

## 5. Find the middleware

Some behaviour never appears in the pipeline sketch because it is Wai middleware.
Find every one, and determine what runs before authentication.

**Verify:** you can explain why a CORS preflight does not need a valid token.

---

## 6. Draw it

The diagram for `docs/pipeline/explanation/the-seven-stages.md`. Every stage,
every type crossing a boundary, every rejection point.

**Draw it from memory first**, then check against `App.hs` and fix. The
corrections are the learning; a diagram copied while reading teaches nothing.

**Verify:** your diagram names the type at each boundary, not just the stage.

---

## 7. Re-predict

Ten new malformed requests, different from stage 1. Aim for ≥8 correct on the
rejection stage.

**Verify:** `probe run --phase 1`. Below 8, go back to step 3 — the frame has a
hole in it, and every later phase will lean on that hole.

---

## Done when

- You narrate the pipeline unaided, naming the function and the type at each
  boundary.
- You predict the rejection stage for 10 malformed requests, ≥8 correct.
- Your diagram matches `App.hs` without re-reading it.
- You can say which stages are pure and why that matters.
- `docs/pipeline/explanation/the-seven-stages.md` and
  `docs/pipeline/reference/rejection-points.md` are written.

---

## Gotchas

- **Descending too early.** The most common way to lose Phase 1. Signatures only.
- **Assuming linearity.** Middleware wraps the pipeline; some things happen
  before and after the stages listed.
- **Assuming `Auth.hs`'s size reflects auth's importance.** It is 34 lines of
  delegation.
- **Confusing `Action` with `ActionPlan`.** `Action` comes from the request
  (`ApiRequest/Types.hs:72`); `ActionPlan` comes from the planner
  (`Plan.hs:131`). Different things, similar names, and mixing them up will
  quietly corrupt your Phase 4 model.
