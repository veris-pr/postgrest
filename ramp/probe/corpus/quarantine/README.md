# quarantine — oracle disagreements

Cases where the oracles disagree with **each other**, not with your port.

Three ways that happens:

1. The real binary does one thing; [`test/io/`](../../../../test/io/) appears to
   assert another.
2. The binary does one thing; [`../../../../docs/`](../../../../docs/) documents
   another.
3. The binary's behaviour changes between versions with no changelog entry.

**None of these are your bug.** A case here is a finding about PostgREST, and
finding them is a side effect of being the only person currently reading the docs
and the source against each other with a mechanical differ in hand.

---

## What to do with one

1. **Move the case here**, recording *both* observed behaviours in the case file —
   not just the one you think is right.
2. **Establish which is authoritative by reading the source.** The source wins over
   the docs, always. The docs describe intent; the source describes behaviour, and
   users get behaviour.
3. **Make the port follow the binary**, and record in the case's `learned:` field
   which source line settled it.
4. **Then decide what it is:**

| Finding | Action | Difficulty |
|---|---|---|
| **The docs are wrong** | A doc fix to [`../../../../docs/`](../../../../docs/). Small, verifiable, welcome. | Easiest legitimate first contribution to this project. |
| **The docs are ambiguous** | A doc clarification. Say what you expected and what happens. | Easy, and genuinely useful. |
| **The binary looks wrong** | Minimize hard, search the issue tracker, then consider filing. | Harder — be sure. |
| **The io suite looks wrong** | Read it again. Upstream's tests are usually right and you are usually misreading a fixture. | Rarely a real finding. |

5. **Keep the case here even after it is resolved**, with the resolution written
   down. It is the record of why the port behaves the way it does at that point,
   and it stops the same question being re-litigated in six months.

---

## Before you file anything upstream

**Write it yourself.** [`../../../../CONTRIBUTING.md`](../../../../CONTRIBUTING.md)
adopts Gentoo's AI policy: no AI-assisted contributions. That covers issue bodies
and PR descriptions as much as code. See [`../../../PLAN.md`](../../../PLAN.md) §8.

Then, in order:

- [ ] Reproduce against the latest `devel` build, not only your checkout —
      upstream asks for this explicitly in `CONTRIBUTING.md`.
- [ ] Minimize to the smallest schema and request that still shows it.
- [ ] Search existing issues and discussions. This project is mature; most obvious
      things are known.
- [ ] Include the schema, the request, both observed behaviours, and the source
      line you believe is responsible.
- [ ] For runtime issues, include SQL logs — `CONTRIBUTING.md` asks for these.
- [ ] Ask in **GitHub Discussions** first when you are unsure whether it is a bug.
      A question costs a maintainer far less than a wrong bug report.

---

## Ledger

| Case | Disagreement | Authoritative | Resolution | Filed |
|---|---|---|---|---|
| _(none yet)_ | | | | |
