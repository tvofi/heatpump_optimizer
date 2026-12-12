R11-OUTSIDE-DHW-DEADLINE: a hot-water window binds from the step it opens in. Closes #4242 (reported by nickles-lee).

A window opening between two 15-minute boundaries (`13:40-13:55`) first bound at the next boundary (13:45), so the tank was ready up to 14 minutes after the time typed, against `docs/configuration.md`'s "The tank is heated in the cheapest hours before each period". The located site, confirmed: `dhw_planner.DhwPlanner._build_dhw_requirements` builds `in_window` from `hour_in_windows(hours_mod[i], day(i + 1))` at each step's start, so `_dhw_window_floors`' `window_starts` rising edge lands on the step after the opening.

The fix, `dhw_schedule.binding_windows`: each window's opening floored onto the step grid (midnight's, which `plan_step.plan_step_start` puts every step on); a window already on the grid is returned as itself, so a schedule whose windows all start on the quarter hour plans unchanged. Every reader asking when the plan's window opens reads it: the planner's `day()` mask and ready step, its countdown (`_dhw_next_window_hours`), the learned ready-energy lookup (`dhw_draws.window_label` with `step_hours`, which keeps the typed label as the key), the coordinator's `dhw_in_demand_window` and `dhw_next_window_in_hours` and boost's tank release (`windows_in_force(..., binding=True)`), and the card's in-window band floor (`clockInDemandWindow(t, windows, stepMin)`). The draw model, the draw learner and the circulation pump keep the minutes typed: water is still drawn at 13:40.

Alternatives, and why each lost: (a) flooring at parse time (`parse_windows`) would rename the learned ready-energy keys and move the draw model's draw to 13:30, which no one typed; (b) testing membership over each step's whole span (`overlap_fraction > 0`) instead of at its start binds the same steps, but is a second membership rule beside `hour_in_windows` that each clock reader (coordinator, boost, card) would have to re-implement as a span test, where the floored windows let every reader keep its point test; (c) refusing off-grid openings at entry would refuse what the documentation already accepts. One owner: the grid rule lives beside `hour_in_windows` in `dhw_schedule.py`, and the coordinator imports nothing new (`windows_in_force`'s `binding` flag).

Brief step (2), a window shorter than one step: the form keeps refusing it (`MIN_WINDOW_MINUTES`, `dhw_window_too_short`); a stored one still parses and now binds the whole step it opens in. The refusal text said such a window "can fall between two steps and never take effect", which this diff makes false: it now says a shorter frame would apply for a whole step and points a set time at a frame started on the quarter hour at or before it, in all six languages (`strings.json`, `translations/{en,sv,nb,da,de,fi}.json`). The silent-mode refusal keeps its text: its windows are not rebound. Step (3): both "When you need hot water" rows of `docs/configuration.md` say an off-grid period applies from the step it falls in, and the Hot water row says a deadline is a short period on the quarter hour at or before it (`Fr 10:30-10:45` for a 10:40 shower), the window's minimum and ready rule applying. Step (4): card and attribute as above.

D12 combination matrix (TRIAGE.md's, each row tested in `tests/dst_checks.py` section "a hot-water window binds from the quarter hour it opens in (#4242)"): every row compares the off-grid window's planned `floor_temps`, `ready_temps`, `in_window`, `legionella_step` and `next_window_in_hours` with its twin typed on the quarter hour at or before it (must be equal) and with the window opened a step later, the old binding (must differ):

| # | row | tested as |
|---|---|---|
| 1 | on a boundary (null control) | `binding_windows` identity check on `06:00-08:30, 13:30-13:45, 23:45-00:15`, plus the goldens below |
| 2 | opens inside a step | `13:40-13:55` = twin `13:30-13:55`, != `13:45-13:55` |
| 3 | tank sensor absent / another tank reading | tank at 30 °C instead of 48 °C, same comparison |
| 4 | weekday selector | `Fr 13:40-13:55` on a Friday |
| 5 | per-weekday override key | `dhw_day_windows` Friday override, default `07:00-09:00` |
| 6 | wraps midnight | `23:50-00:10` = twin `23:45-00:10` |
| 7 | legionella due the same day | 500 h since the last cycle; the cycle step must be planned (not moved) |
| 8 | away floor / holiday tier | away: minimum and idle at 20 °C; holiday: an empty holiday tier suppresses the window, as it does every window |
| 9 | DST change day | `03:40-03:55` on 2026-03-29 from 01:00 Europe/Stockholm |
| 10 | under 15 minutes | `13:40-13:50` (stored; the form refuses it) binds the 13:30 step |
| 11 | learned ready energy | `dhw_window_ready_energy` keyed on the typed label reaches the window, and differs from row 2's plan |

The coordinator's flag, countdown and boost's release are checked at 13:35 (inside the step the window binds from: `True, 0.0, True`) and at 13:25 (null control: `False, 0.08, False`).

## Head

`eaadaaba11dcf821b2d8494f98e2f598ae4d295b` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4253.md`. The authored code head is `81cf96e8661e9ff977be7cd1acb8c8240744101a`.

`57008bc111c63b4be764c283c739978f7b65dd1f` merges origin/main `15612092bf` into the authored code head `81cf96e8661e9ff977be7cd1acb8c8240744101a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`81cf96e8661e9ff977be7cd1acb8c8240744101a`, which merges origin/main `dc0facbae733e874449a7733d8f349964c8c68a0` (its tip at 2026-12-12T14:28Z; GitHub's driverless merge conflicted on `tests/structure_budgets.json`, which the clone's ledger driver resolves to both deltas: class_excess_loc 16943, module_excess_loc 21575) into the authored head `e7d8d7413f9497b6a19eb39f139fc86f6ce1c1c7`, cut from `86376ab448247b5e178948834d01d488c32c617a`. Main's side touches `optimizer.py`'s two-zone setpoints and `tests/features_plan.py`, nothing this diff reads. Re-taken at this head: the harness verdict, the scoped gate (all 36), golden drift against `dc0facbae733`, `tests/structure.py`; the mutation probes and the card mutant ran at `e7d8d7413f`, whose production and test trees this head carries unchanged.

## Mutation proof

Each line the fix changes 1:1, restored to its base text, is killed by the census: `python3 tools/audit/seat/mutant_run.py --probe --diff 86376ab448...HEAD --mutant 'custom_components/heatpump_optimizer/<file:line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub HASTUB_TZ=Europe/Stockholm python3 tests/dst_checks.py'`, line numbers at the head:

- `PROOF custom_components/heatpump_optimizer/dhw_planner.py:892 LINE_REVERT: killed by tests/dst_checks.py, which the diff changed; green on the head and on an inert edit` (the planner's mask, the fix itself)
- `PROOF custom_components/heatpump_optimizer/dhw_planner.py:108 LINE_REVERT: ...` (the countdown)
- `PROOF custom_components/heatpump_optimizer/dhw_planner.py:925 LINE_REVERT: ...` (the learned ready-energy lookup)
- `PROOF custom_components/heatpump_optimizer/dhw_draws.py:176 LINE_REVERT: ...` and `dhw_draws.py:178` (the label, plain and wrapping)
- `PROOF custom_components/heatpump_optimizer/boost.py:1015 LINE_REVERT: ...` (boost's release)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:5912 LINE_REVERT: ...` (flag and countdown attribute)

The card, by hand (JavaScript, outside `mutant_run.py`): `clockInDemandWindow(p.t, windows, stepMin)` reverted to `clockInDemandWindow(p.t, windows)` in a `git archive HEAD` copy, then `python3 tests/plan_view.py && node tests/card.mjs`: exit 1, `FAIL  a window opening inside a step floors that step's lo, as the plan binds it (#4242)`, `1 CARD CHECK(S) FAILED`; unmutated, `ALL CARD CHECKS PASSED`.

The diff-mutant pass (`prepr.sh`, `MUTANT_CMD` the census) left three mutants alive at `347dec5dfd`; two got killing checks, probed at the head with the same command: `PROOF custom_components/heatpump_optimizer/dhw_planner.py:108 RETURN_DEL` (the countdown's value, 1.5 h from 12:00 to the 13:30 step) and `PROOF custom_components/heatpump_optimizer/dhw_schedule.py:454 CONST_SWAP` (the unbound default keeps the minutes typed, which the circulation pump and the draw learner read). The third, `coordinator.py:5909 LINE_REVERT`, restores a docstring line: no behaviour, kept for the reader, the one mutant the pass leaves alive at this head.

The failing-test-first order: the census imports `binding_windows`, which does not exist at the base, so the revert mutants above are its red runs.

## Null control

- The harness's own null arms: `morning` (no added window) and `aligned` (`13:30-13:45`, `10:30-10:45`) print byte-identical `RESULT` lines at the base and the head (figures below); the perturbation `--no-window` drops the added window and exits 1 with `VERDICT deadline_expressible=no offgrid_window_binds_late=no`.
- Every window on the 15-minute grid binds as typed: the enumerator below over all 1440 minute starts returns each of the 96 grid starts unchanged.
- Goldens unchanged: `GOLDEN_MODE=drift` against the merge base (below); no claim file touched (`git diff 86376ab448...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing).

## Figures

- Harness at the base, `VERDICT deadline_expressible=yes offgrid_window_binds_late=yes shower=13:40 morning=44.2 deadline_1340=43.2 aligned_1330=45.6`, exit 0; at the head `VERDICT deadline_expressible=yes offgrid_window_binds_late=no shower=13:40 morning=44.2 deadline_1340=46.2 aligned_1330=45.6`, exit 0: `PYTHONPATH=tests/hastub:tests:custom_components python3 $EXPORT/dev/audit/intake/4242/repro_deadline_window.py`, `$EXPORT` = `git archive b386d08b3dd78714b2999e5f19b1996f0b07c62b` (sha1 of the harness `1752678adb1653df23392f3da4b2afd7354a3991`), run in a `git archive 86376ab448` copy and in this worktree. The 13:40 `deadline` arm: tank at 13:30 43.2 -> 46.8 °C, the last charge before the shower 08:45 -> 13:00, the charge inside the shower's step 13:30 -> none; 10:40 arm alike (43.9 -> 46.9 °C at 10:30).
- Perturbation at the head, `--no-window`: `VERDICT deadline_expressible=no offgrid_window_binds_late=no`, exit 1 (same command with `--no-window`).
- `binding_windows` domain, 1440 starts (one per minute, 15-minute windows), 96 on the grid returned identical, 1344 off it floored with the end kept: `PYTHONPATH=tests/hastub:custom_components python3 -c` over `dhw_schedule.binding_windows([(m/60, ((m+15)%1440)/60) for m in range(1440)])`.
- DST / quarter-grid checks, 142 passed: `PYTHONPATH=tests/hastub HASTUB_TZ=Europe/Stockholm python3 tests/dst_checks.py`.
- Architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff 86376ab448`.
- Scoped gate, `MODE: SCOPED -- 36 script(s) run, 5 scoped out`: `python3 tests/closure.py select --diff dc0facbae733...` then each `scope.run` script under `PYTHONPATH=tests/hastub`. All 36 green at this head's tree, four after a repair in this branch: `tests/doc_claims.py` (comment ratchet, the census comment's first sentence over 40 words), `tests/entities.py` (the D17-s3-51 census's pre-fix plant anchor named the old countdown call), `tests/features.py` (`_dhw_next_window_hours` called without `dt`), `tests/structure.py` (two improved rows recorded). Each repaired check re-run green alone: `comment_ratchet.gate("origin/main")`, `tests/entities.py` through its census section, the features block's three calls.
- Golden drift, 56 scenarios, none unclaimed, none stale: `GOLDEN_MODE=drift GOLDEN_REF=dc0facbae733e874449a7733d8f349964c8c68a0 python3 tests/golden.py`.
- class_excess_loc 16947 -> 16944 and module_excess_loc 21578 -> 21576 at the authored head (the merge records 16943 and 21575, main's own -1 each added): `python3 tests/structure.py`.
- Kernels, red on none of SkylakeX Haswell Sandybridge Nehalem: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/dst_checks.py` (with `HASTUB_TZ=Europe/Stockholm`).

## Unpinned sites

Each probed at the head, `mutant_run.py --probe --diff 86376ab448...HEAD --mutant '<key>' --cmd 'env PYTHONPATH=tests/hastub HASTUB_TZ=Europe/Stockholm python3 tests/dst_checks.py'`, each `PROOF`; pinned by `mutation-autofix` after the push:

- `custom_components/heatpump_optimizer/coordinator.py:5912 RETURN_DEL`: killed by `tests/dst_checks.py` (the coordinator's flag and countdown); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_draws.py:176 CMP_BOUND*2`: killed by `tests/dst_checks.py` (the label at the step a window binds from, and at its end); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_draws.py:178 CMP_BOUND*2`: killed by `tests/dst_checks.py` (the wrapping label, both ends); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:108 RETURN_DEL`: killed by `tests/dst_checks.py` (the countdown's value); pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:484 RETURN_DEL`: killed by `tests/dst_checks.py`; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_schedule.py:568 RETURN_DEL`: killed by `tests/dst_checks.py`; pinned by `mutation-autofix`.

Two ledger pins staled by the edited lines (`_dhw_effective_windows RETURN_DEL ba9098c8`, `_dhw_next_window_hours RETURN_DEL b05d0cee`) are deleted by hand, the repair `ci_predict.py`'s ledger arm names; the first two keys above are their lines re-drawn.

## Red checks

- `tests / mutation` at 81cf96e8661e: red by construction on the 6 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

