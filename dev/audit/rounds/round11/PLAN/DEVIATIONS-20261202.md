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
| (k) edges added | none | `R11-SEAM-solver-coopt` and `R11-SEAM-store-cells` after `R11-OUTSIDE-START-APPROACH`; `R11-SEAM-learners-freeze-walk` after `R11-OWNER-BOOST-DURATION`; `R11-SEAM-docs` after `R11-SEAM-combi-split` | open pull requests 3907 and 3998 on the hot files; ADR-010 decision 1 for the docs edge |
| (l) owner acts re-homed | carries 184 to 186 on the holding group | on `R11-DX0-OWNER-ACTS`, no fixer | the owner's acts; their text is in no file of the plan branch |
| (m) instrument and policy carries re-homed, **pending owner confirmation** | 22 carries held for round 12; eight destinations `deferred` under the owner's ruling of 2026-11-17 ("survivors are built in R12") | each carry on the `R11-CARRY` group owning its file; the eight destinations `not-started` | the ruling quoted above, read as an owner order under card P11; the reading is the orchestrator's, so the row waits on the owner. Unconfirmed, the 22 stay on the holding group as input to round 11's own round-end instrument triage |
| (n) closure and critical path | closure 2026-12-10T13:19Z, critical path 156.51 h (live roster, start 2026-12-02T09:00Z) | unchanged in both amended rosters | `replan.py`; `R11-OWNER-WOOD-COST-SAVING` finishes 11.0 h later and `R11-SEAM-store-cells` is the second-last finish, 12.85 h before closure |

## Lint state

`node tools/policy/brief_lint.mjs dev/programme/rosters/wave-r11-groups.json`,
run in a checkout of `origin/main` `e7c66fb4a4` with each roster in place:
the live roster (`8171435b99`) reads one error, in the brief of
`R11-OUTSIDE-DUTY-LEDGER-KEPT` (a `duty_ledger.py:41` pin whose anchor now
sits at two other lines). Both amended rosters read the same one error and no
other. The five new briefs add no error.
