Audit and reconcile Round 12 N-zone and Round 13 per-room design docs against `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) per owner ruling 2026-12-25 (`dev/programme/RULINGS.md` lines 453-454: design Round 13's per-room zones now; building stays in Round 13). No production code is touched and no PR is opened.

Deliverables live under `dev/audit/rounds/round12/design-nzone-r13/`: `RECONCILIATION.md`, reconciled `r13-per-room/{design.md,part-1-solver.md,part-2-actuation.md,part-3-flow-card.md,answers.md}`, and `r13-per-room/recut-valve.txt`.

## Head

9d5c348ffef4f489d03eb2e42296c841298dc7ce

## Mutation proof

n/a: documentation-only reconciliation under `dev/audit/rounds/round12/design-nzone-r13/`; `python3 tests/closure.py select --diff origin/main` returns `MODE: SCOPED -- 0 script(s) run, 44 scoped out`. No executable code changed.

## Null control

Before reconciliation, `node tools/policy/brief_lint.mjs` on wrapped copies of `design/r13-per-room-r5` (`50a19362678f029a540afa6ae3e907241fd0f29c`) reported 50 errors and 15 warnings against `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`. After reconciliation, all five R13 markdown docs report 0 errors (8 warnings total, of which 5 are the synthetic wrapper's `#2733` issueless warning and 3 are anchor-less line citations). `python3 tests/layout.py --enforce --guard --base origin/main` reports `GUARD: 0 refusal(s) against 5058e9d1086f`.

## Audit summary (missing, unreviewed, and blocked items)

- **Missing design / harness (`R13-VALVE-UA-LEARN`):** no design ref, review, roster entry, or committed `valve_ua` harness (spike on `50a19362678f` has 0 hits for `valve_ua`, `cl_fixed`, `\blem\b`; `recut-valve.txt` §3 omitted two round-3 cells and left `equal rooms | at wanted | leaky light` at mean `+0.91`, SD `7.19`, max `+5.59` at 30 min). Blocks lifting E8 (`throttled_valve`).
- **Unmerged Stage A predecessors:** `R12-NZONE-SOLVER` (`8c4cc0581d0b`), `R12-NZONE-CYCLE-SURFACE` p1 (`5f298b3f2dbd`) + p2 (`cb41cd00b571`) + unbuilt p3 (`ZoneView`, `ZoneGroupTempSensor`, `zone_identifiability`), `R12-NZONE-CONFIG-FLOW` (`3c0fa55666cd`, restoring `ZoneActuationSlot` removed by `68cabfb91f` and adding the zone editor and answers modules), and `R12-NZONE-CARD-DOCS` (`c530e75d38ca`, still carrying stale `health.zone_why_neighbour_unread`) are not yet ancestors of `origin/main` `5058e9d1086f`.
- **Stage A drift vs `origin/main` `5058e9d1086f`:** unmerged R12 handoff branches still reference `store.DOMAINS` (moved to `store_schema.DOMAINS` in `10d1fa11ab`); `ADR-R12-035` `target_id` deviation agreed in `design-verdict/r12-nzone-cycle-surface` (`6c8398ba56f7`) is not yet written into the plan ADRs on `handoff/audit-r12-plan-nzone-amend` (`d3822d506570`).
- **Open owner decisions & baseline:** owner decisions 1-4 in `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/design.md` remain open; `archscore` baseline captured at `4a44a6f342` (`hub_solve_writes: null`) must be re-measured per Round 13 part at its merge base.

## Figures

- `git ls-remote origin '*nzone*' | wc -l`: 237 refs total (13 design, design-verdict, or plan-verdict refs).
- `git diff --name-only cc12b094e7bc..5058e9d1086f | wc -l`: 297 files changed between Round 5 review base `cc12b094e7bc` and `origin/main` `5058e9d1086f`.
- `node tools/policy/brief_lint.mjs` (raw `design/r13-per-room-r5` `50a19362678f`, per doc): `design.md` 23 errors / 4 warnings, `part-1-solver.md` 6 errors / 2 warnings, `part-2-actuation.md` 8 errors / 4 warnings, `part-3-flow-card.md` 5 errors / 2 warnings, `answers.md` 8 errors / 3 warnings (50 / 15 total).
- `node tools/policy/brief_lint.mjs` (reconciled `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/`, per doc): `design.md` 0 errors / 2 warnings, `part-1-solver.md` 0 errors / 1 warning, `part-2-actuation.md` 0 errors / 3 warnings, `part-3-flow-card.md` 0 errors / 1 warning, `answers.md` 0 errors / 1 warning (0 / 8 total).
- `node tools/policy/brief_lint.mjs` (raw R12 N-zone design refs against `5058e9d1086f`): `design/r12-nzone-physics-reconcile` (`78359e6f99eb`) 88 errors / 13 warnings, `design/nzone-solver` (`3dad8dc1cabb`) 19 errors / 5 warnings, `design/r12-nzone-cycle-surface` (`75477dff6672`) 9 errors / 1 warning, `design/r12-nzone-learner` (`899771efee00`) 11 errors / 1 warning.
- `python3` AST count of distinct `.const` imports in `custom_components/heatpump_optimizer/services.py`: 48 (down from 50 stated at `d7de0b05fb`).
- `tests/structure_budgets.json` metric count excluding `recorded_at`: 25 (up from 21 stated in `design/r12-nzone-physics-reconcile`).
- `python3 tests/closure.py select --diff origin/main`: `MODE: SCOPED -- 0 script(s) run, 44 scoped out`.
- `python3 tests/layout.py --enforce --guard --base origin/main`: `GITIGNORE: 0 finding(s)`, `GUARD: 0 refusal(s) against 5058e9d1086f`.
- `git diff origin/main..HEAD -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md | wc -l`: 0.

## Red checks

none

## Forward-carry

n/a: audit-only handoff with no PR opened; all open items are recorded with owners (`R13-VALVE-UA-LEARN`, `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CARD-DOCS`, `R13-PREP-PER-ROOM-DESIGNS`) in `dev/audit/rounds/round12/design-nzone-r13/RECONCILIATION.md` §5 and the summary section above (the offline `prepr.sh` check resolves the tracked roster ref to `origin/handoff/audit-r11-roster`, which predates the Round 12 roster on `origin/handoff/audit-r12-roster`).

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
