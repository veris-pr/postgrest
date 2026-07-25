# Docs — Plan

Module guide: [../../modules/plan/README.md](../../modules/plan/README.md)
· Work order: [../../modules/plan/HOWTO.md](../../modules/plan/HOWTO.md)
· Phase: 4

**Ports:** `src/PostgREST/Plan.hs and src/PostgREST/Plan/*`

Four quadrants, four different jobs. A doc doing two of these jobs is two
docs. Status values: `planned`, `draft`, `done`.

Docs are a phase deliverable — **phase 4 is not done while any doc below is
still `planned`.** Add a row before you start writing so this index never
lags the work.

### tutorials/

Writing rules: [tutorials/HOWTO.md](tutorials/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `plan-a-three-level-request.md` | 4 | planned | Build the plan for a three-level nested read by hand, then check it. |
### how-to/

Writing rules: [how-to/HOWTO.md](how-to/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `draw-an-embedding-tree.md` | 4 | planned | Turn a nested request into a tree on paper before running it. |
### reference/

Writing rules: [reference/HOWTO.md](reference/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `plan-types.md` | 4 | planned | Scope ledger: the ActionPlan variants and their fields. |
| `negotiation.md` | 4 | planned | Content negotiation: available handlers, matching rules, the conditions that produce 406. |
### explanation/

Writing rules: [explanation/HOWTO.md](explanation/HOWTO.md)

| Doc | Phase | Status | Abstract |
|---|---|---|---|
| `the-embedding-tree.md` | 4 | planned | Resource embedding as a tree, and why planning it separately from generating SQL is what makes nesting tractable. |
| `disambiguation.md` | 4 | planned | Two foreign keys to the same table. How upstream decides, when it refuses, and the shape of the hint it returns. |
| `coercion-resolution.md` | 4 | planned | Why every field carries a resolved type by the end of planning, and what goes wrong without it. |
