Fix review: merge eaadaaba11dcf821b2d8494f98e2f598ae4d295b

bus-nonce: e122a60c82789b5e05d6034604622928
pending-ci: arch-score / arch-score, governance / env-matrix, governance / instrument-self-tests, tests / briefs, tests / closure-scope, tests / mutation-pins (1), tests / mutation-pins (2)

Round 1 (first review of #4253; no reviewed head before). Full scope. Reviewed in detached worktrees at `eaadaaba11dcf821b2d8494f98e2f598ae4d295b`, merge base `15612092bf12006db7b44b28a458e807f25312f0`.

## Notes

- Note: vacuous-probe: `vacuous_probe.py` (proto/vacuous-probe) prints rule C `LINE-REVERT UNMEASURED` for `dhw_draws.py:178`, `dhw_planner.py:91`, `dhw_planner.py:1249` and `dhw_schedule.py:476`, which the body does not answer in a form the probe parses (`dhw_draws.py:178` is named in the body's mutation proof, after `and`). I ran each line revert at the head: all four killed by `tests/dst_checks.py` (M7, M13, M14, M15 in `ev/mut_b.txt` and `ev/mut_c.txt`), so no mutant survives and `mutation-vacuous` (fix-review.md step 1: "if nothing fails") does not apply. The round note's "for a reviewer, is a mutation-vacuous block" for an unanswered probe line whose mutant is killed would change fix-review.md C5 (paperwork is a note) and step 1's definition; recorded as pending owner confirmation, quoting it, and not acted on. Carry: dismissed: every probe line measured killed at the head by the reviewer; the body gap is paperwork
- Note: issue-scope: the body says `Closes #4242`, a design request whose deadline-temperature option `TRIAGE.md` (at `b386d08b3dd7`) routes to a question for the reporter, not to this group; closing it leaves that question to the reply drafted in TRIAGE.md. Carry: dismissed: the routing is TRIAGE.md's, on main's intake record, and a reporter's answer reopens it

## Evidence

Mutation proof (step 1), my own driver `ev/mut.py` / `ev/mut2.py` (each mutant applied alone in its own worktree, `tests/dst_checks.py` under `PYTHONPATH=tests/hastub HASTUB_TZ=Europe/Stockholm`, restored after). Unmutated head: `ALL 142 DST / QUARTER-GRID CHECKS PASSED` (`ev/dst_head.txt`). All 15 KILLED, each by a FAIL line naming the stated reason, not only a crash:
- M1 planner mask `day()` unbound; M2 countdown unbound; M3 ready-energy label without `dt` (row 11 fails); M4 boost without `binding=True` (13:35 boost False); M5 coordinator without `binding=True` (13:35 flag False, 0.08 h); M6/M7 label opens->start, plain and wrapping; M8 `binding_windows` identity; M9 ceil instead of floor (the old late binding); M10 default step 30 min (null-control check fails); M11 `binding` flag ignored; M12 binding always (the unbound-reader check fails); M13/M14 the `dt` parameter and its call reverted (TypeError plus the census null control); M15 `dhw_schedule.py:476` reverted to `return windows_for_day(` (countdown and coordinator checks fail).
- Card (by hand, a `git archive` copy at the head): `clockInDemandWindow(p.t, windows, stepMin)` -> `clockInDemandWindow(p.t, windows)`: `FAIL  a window opening inside a step floors that step's lo, as the plan binds it (#4242)`, `1 CARD CHECK(S) FAILED`; unmutated `ALL CARD CHECKS PASSED` (`ev/card_*.txt`).
- Kernels: `cloud-setup.sh --kernels python3 tests/dst_checks.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none (`ev/kernels_dst.txt`).

Finder's harness (step 2): `dev/audit/intake/4242/repro_deadline_window.py` at `b386d08b3dd7` (blob `c35898569d9d`, sha1sum `1752678adb16`, as the body names), run in a `git archive 86376ab448` copy and a `git archive` copy of the head:
- base: `VERDICT deadline_expressible=yes offgrid_window_binds_late=yes shower=13:40 morning=44.2 deadline_1340=43.2 aligned_1330=45.6`, exit 0.
- head: `VERDICT deadline_expressible=yes offgrid_window_binds_late=no shower=13:40 morning=44.2 deadline_1340=46.2 aligned_1330=45.6`, exit 0; deadline arm 13:40 tank_h30 43.2 -> 46.8, last charge 08:45 -> 13:00, charge after none; 10:40 arm tank_h30 43.9 -> 46.9. Matches the body's Figures.
- Null arms `morning` and `aligned` byte-identical base vs head (`ev/harness_base.txt`, `ev/harness_head.txt`). Perturbation `--no-window` at the head: `VERDICT deadline_expressible=no offgrid_window_binds_late=no`, exit 1 (`ev/harness_head_nowindow.txt`).

Null control / claims (steps 3, 4): `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 15612092bf12`: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56 committed fixture(s)` (`ev/env_drift_all.txt`); both claim files untouched three-dot.

Step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` untouched three-dot (`ev/version_claims_diff.txt`, empty stat).

Step 6, class: the defect is one seam (the step-start membership test against a typed opening). Enumeration, my own: `git grep` at the head over `custom_components` for `windows_in_force(`, `hour_in_windows(`, `hours_until_next_window(`, `window_label(`, `overlap_fraction(`, `_dhw_windows_at(`, `dhw_demand_windows`, `_dhw_effective_windows(`, plus the card's `clockInDemandWindow`. Every reader of the window's opening time binds (planner mask and `prev_in_window`, countdown, ready-energy lookup, coordinator flag and countdown, boost release, card band); the rest read draw quantity or the typed label (`thermal_model.py:943`, `coordinator.py:4440-4447`, `dhw_learning.py:702-705`, `coordinator.py:4350/7731` labels) or the circulation pump (`pump_schedule.py:45-75`), which the body dispositions; quiet/silent/tariff/grid-fee windows are other schedules. `PLAN_STEP_HOURS` (`plan_step.py:27`) and `OptimizationConfig.time_step_minutes` (15) agree, so the coordinator/boost default and the planner's `dt` floor to the same grid.
D12 (owner order): the matrix's 11 rows are each driven by `tests/dst_checks.py` "every D12 row" (M1 fails on all of rows 2-11). Row 3 is tested as a different tank reading rather than an absent sensor; no changed line reads a tank sensor, so the sensor axis is not reached by this diff. Buffer, secondary heat, mixing valve, emitters, zones, cooling: no changed line reads them.

Step 7: the body names head `eaadaaba11dc...`, the head measured.
Step 13: `git merge-tree --write-tree origin/main eaadaaba11dc` rc 0 (`ev/merge_tree.txt`).
Step 14: `tests/structure.py` at the head `STRUCTURE RATCHET PASSED`, `class_excess_loc=16852`, `module_excess_loc=21580` (`ev/structure_head.txt`): both rows move down only; the drop is the planner's comment rewritten shorter beside the behaviour change, a tightening, not a raise. No mutation-ledger pin added; two staled pins deleted for lines the diff rewrote, re-drawn as the body's unpinned sites.
Step 16: no new refusal on an actuator write; boost's tank release opens from the step the window binds from.

CI (step 11): `merge_train.py classify eaadaaba11dc --pr 4253` polled 16:09-16:42 UTC, every read `WAIT eaadaaba11dcf821b2d8494f98e2f598ae4d295b pending: gate red: none`. Check-runs at 16:42: `tests / mutation` failure, the red the body's `## Red checks` answers (by construction on the six unpinned sites, `mutation-autofix` pinning; `mutation-pins (1)`, `(2)` in progress). Every other completed check success, neutral or skipped (`ev/checks_live.txt` at 16:21). Not re-run here (CI's heavy runs are cited).
