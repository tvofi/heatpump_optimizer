# Deviations from the plan, 2026-12-02

Recorded under `orchestrator.md` section 2b. Revision 5 and the deviations of
`DEVIATIONS-20261125.md` and `DEVIATIONS-20261126.md` stand for everything not
named here. The reason for every row is the owner's ruling of 2026-12-02,
"Nothing is to be deferred to round 12", and the orchestrator's un-deferral of
`R11-INTAKE-R10-RESIDUE` under mandate 6893738184; `CHANGES-R6.md` is the plan
revision.

| deviation | before | after | reason |
|---|---|---|---|
| (h) `R11-INTAKE-R10-RESIDUE` un-deferred | `deferred`, 30 open carries held for round 12's architect (revision 4) | `carries-open` while the queue runs, `done` at the last mark: 25 carries moved, 2 merged, 3 routed to the owner | the ruling quoted above |
| (i) five groups added | none | `R11-SEAM-solver-coopt` (L, designer), `R11-SEAM-store-cells` (L, designer, three parts), `R11-SEAM-combi-split` (L, designer), `R11-SEAM-learners-freeze-walk` (M), `R11-ADVISOR-BRACKET-DAY` (S) | five carries with no receivable owner on their seam; `CHANGES-R6.md`, "New groups" |
| (j) one carry of `R11-DHW-CANDIDATE-STAGE` re-homed | on that group, routed by pull request 3995 to "the co-optimisation seam; no live receivable group holds it" | on `R11-SEAM-solver-coopt`, with carry 177 of the same root | the seam now has a group |
| (k) edges added | none | `R11-SEAM-solver-coopt` and `R11-SEAM-store-cells` after `R11-OUTSIDE-START-APPROACH`; `R11-SEAM-learners-freeze-walk` after `R11-OWNER-BOOST-DURATION`; `R11-SEAM-docs` after `R11-SEAM-combi-split` | open pull requests 3907 and 3998 on the hot files; ADR-010 decision 1 for the docs edge. **Risk, dated:** the docs edge rests on 10.4 h of projected float that prices no design; `Design review: approve` on `R11-SEAM-combi-split` by 2026-12-07T02:16Z keeps it whole. **Fallback:** no approve at 2026-12-07T12:41Z, the edge is dropped for a hot-file order on `README.md` and `docs/configuration.md`, recorded as a further deviation (`CHANGES-R6.md`, Risks) |
| (l) owner acts re-homed | carries 184 to 186 on the holding group | on `R11-DX0-OWNER-ACTS`, no fixer | the owner's acts; their text is in no file of the plan branch |
| (m) instrument and policy carries re-homed, **pending owner confirmation** | 19 carries held for round 12; eight destinations `deferred` under the owner's ruling of 2026-11-17 ("survivors are built in R12") | each carry on the `R11-CARRY` group owning its file; the eight destinations `not-started` | the ruling quoted above, read as an owner order under card P11; the reading is the orchestrator's, so the row waits on the owner. Unconfirmed, the 19 stay on the holding group as input to round 11's own round-end instrument triage. The three bound for `R11-CARRY-FIXER-CONTRACT`, un-deferred already, move in section A in both answers |
| (o) `R11-CARRY-FIXER-CONTRACT` part 2 | `carries-open` at `ae31cab3a2`, part 1 merged as pull request 4004 (`fe561d0597`) with its five carries unmarked, `next_step` "dispatch the fixer" | `not-started`, the five marked implemented at `fe561d0597`, carries 124, 153 and 157 added as part 2, `next_step` naming part 2 only; part 2 pays for its `fixer.md` and `designer.md` text, both at their caps | the group is un-deferred already; a `carries-open` group receives no carry (`roster_lib.carry_receivable`) |
| (n) closure and critical path | closure 2026-12-10T13:19Z, critical path 156.51 h (live roster `ae31cab3a2`, start 2026-12-02T09:00Z) | unchanged in both amended rosters | `replan.py`; `R11-OWNER-WOOD-COST-SAVING` finishes 11.0 h later and `R11-SEAM-store-cells` is the second-last finish, 12.85 h before closure |

## Lint state

`node tools/policy/brief_lint.mjs dev/programme/rosters/wave-r11-groups.json`,
run in a checkout of `origin/main` `4a08b5f060` with each roster in place
(revision 7): the live roster (`ae31cab3a2`) reads one error, in the brief of
`R11-OUTSIDE-DUTY-LEDGER-KEPT` (a `duty_ledger.py:41` pin whose anchor now
sits at two other lines), and 31 warnings. Both amended rosters read the same
one error and no other. The five new briefs add no error.

Warnings: 31 live, 35 with sections A and O, 34 with all three. The five new
groups each add one warning, "a live group lists no issue in `issues` or
`fixes`" (#2733 invariant 2): `R11-SEAM-solver-coopt`, `R11-SEAM-store-cells`,
`R11-SEAM-combi-split`, `R11-SEAM-learners-freeze-walk` and
`R11-ADVISOR-BRACKET-DAY`. Each is cut from a carry, and no issue holds its
work; filing one only to clear the warning is what CLAUDE.md's "an issue is
what you write when you cannot act" refuses. The same warning leaves with
`R11-DHW-CANDIDATE-STAGE` (`done` in both), and, with section B, with
`R11-INTAKE-R10-RESIDUE`: hence 35 and 34.

## Deviation (p): R11-OWNER-WOOD-COST-SAVING and R11-OUTSIDE-HYBRID-SOURCE edge flipped (2026-12-03T10:24Z)

| | Plan | Now | Reason |
|---|---|---|---|
| `after` edge | `R11-OWNER-WOOD-COST-SAVING` after `R11-OUTSIDE-HYBRID-SOURCE` | none on `R11-OWNER-WOOD-COST-SAVING`; `R11-OUTSIDE-HYBRID-SOURCE` part 4 waits on `R11-OWNER-WOOD-COST-SAVING`, held as a carry of the hybrid group, not as an `after` edge | Orchestrator decision under design.md section 7, third case (design-verdict d066bf9f06): the wood group builds the per-source interface now, with wood as the first supplier. An `after` edge on the hybrid group would make parts 1 to 3 wait on wood; they do not. Roster at c1316c3845. |
