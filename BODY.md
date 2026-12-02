Duty seam, the two residuals pull request 3848 stated. Thanks to Bankaifan, whose pull request 3848 found the step-0 exemption and built the charge flag this change finishes.

(1, Carry 0, item 9dd174d5: built.) A stop pending in a hot-water leg no longer reads as a charge under way. `duty_switch.solve_fields` gives `pump_signals.with_dhw_under_way` the newest reading: a pending change's class. `duty_switch.running_now` and the start count it feeds are unchanged. When no class is read at all (no source configured, unavailable, the element's draw on the meter, or before the first confirmed edge), the flag keeps the planned draw. A pump with no running signal at all therefore keeps a hot-water leg's first-step charge. No reading on that pump can tell a charge that is running from one the pump refused. Judging it there would cut every real charge at the first re-plan past its start temperature. `tests/block_duty.py` pins this ("with no running signal a hot-water leg keeps the planned draw's charge under way"), and it is the residual the harness below counts at the head.

(2, Carry 1, item 28656f4b: built.) The what-if reads the live solve's flag. The record keeps it (`solved_charge`), and `duty_switch.solved_fields` hands the what-if that flag with `solved_running`, replacing the state's default of a charge under way. Both helpers return the `SolveInputs` fields as a mapping, the shape `planner_fields` already uses. `seam_cut_total` therefore stays at 414 and needs no raise, and the coordinator class is 3 lines shorter (re-recorded in commit e2973037, reason in its message).

The measurement covers the shape in pull request 3848's body: a re-plan with the signal unsettled while the compressor heats and the tank sits above set-point less hysteresis (2026-11-21, tank 46.5 °C, start below 46 °C), with the settled-signal twin as the control. At the base that shape already reads no charge under way in every signal state, because the executing heating step fails `with_dhw_under_way`'s mode test whatever `running` says. The residual lived in a hot-water leg whose compressor is stopped (the 2026-11-22 shape once in the leg).

Alternatives considered. (a) Reading no charge under way on a missing signal too: this cuts real charges on a signalless pump, as above, so it was not taken. (b) Changing `running_now` itself to read the pending class: this would move the start count and the golden fixtures the brief does not ask to move, so it was not taken. (c) Wiring the what-if through `pump_signals.with_dhw_under_way` afresh: a what-if must read what the live plan read, not a newer reading, so it was not taken.

## Head

e29730375a56396207fd1a1f1fc75873b8a42199, measured at merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc. origin/main was 5b5d86ff383a at 2026-12-02T17:18:53Z, and `git merge-tree --write-tree origin/main HEAD` reports no conflict.

## Mutation proof

Hand mutants, each on a `git archive` copy of the head, run with `PYTHONPATH=tests/hastub python3 tests/block_duty.py`:
- MA, arm 1 removed (`newest = running`): fails "a stop pending in a hot-water leg is no charge under way, though the start count keeps the planned draw".
- MB, arm 2 removed (`solved_fields` returns `replace(state)`): fails "a what-if reads the live solve's charge flag and running reading, on a copy of its state".
- MC, a pending unknown class read as a class (`... else pending[0]` without `pending[0] is None`): fails "with no running signal a hot-water leg keeps the planned draw's charge under way".
- MD, the coordinator's what-if put back to `state=replace(state), compressor_running=...solved_running` and run through `tools/audit/seat/features_block.py 'R.section("R11-OUTSIDE-HONEST-STARTS-RUNS' 'R.section("#3616: a floor-return reading far'`: fails "the what-if solve takes the reading and the charge flag the live plan was solved with, not fresh ones: the two start counts the card compares share r[-1]".
- NULL, a comment-only edit to `solved_charge`'s comment: all 168 block-duty checks pass.

Diff mutants: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc...HEAD --path custom_components/heatpump_optimizer/duty_switch.py --cmd "python3 tests/block_duty.py"` ran the 10 mutants that `--list` names on `duty_switch.py` and printed no SURVIVED line (the driver prints survivors only), rc 0.

## Null control

At merge base 95e30c6d, `dev/audit/harnesses/r11_recut_dhw_step0_residual.py` (sha1 0e93c826ba89f2b46b5da610fcacfe62b3174dac, landed here) reads `kept_not_running=2`. Those are the stopped hot-water leg under an unsettled signal and under a missing signal. At the head it reads 1, the missing signal only (accepted above). The settled-signal arm is the control: `kept_settled_wrong=0` at both ends. In the 2026-11-21 heating shape all three signal states read no charge under way and drop the run, at both ends. In the hot-water-leg shape with a running charge (tank 47.5 °C) all three keep it, at both ends.

## Figures

- kept-not-running count at base: `kept_not_running=2`, `kept_settled_wrong=0`. Command: `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_recut_dhw_step0_residual.py`, run in a `git archive 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc` copy of `custom_components` and `tests/hastub`.
- kept-not-running count at head: `kept_not_running=1`, `kept_settled_wrong=0`. Command: the same harness at the head.
- seam_cut_total 414 -> 414, class_excess_loc, max_class_loc and module_excess_loc each -3. Command: `python3 tests/structure.py`.
- Architecture score: dS +0.0006 IMPROVES (coord_footprint 2476 -> 2475). Command: `python3 tools/audit/archscore/score.py --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`.
- Scoped gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc ./tests/run.sh` printed `MODE: SCOPED -- 26 script(s) run, 11 scoped out` at c54e195c. Three scripts failed there: `tests/features.py` (the duty_switch census named `running_now`), `tests/doc_claims.py` (one docstring sentence over 40 words) and `tests/structure.py` (gains not recorded). Each is repaired at e2973037. Each repair was re-run alone and passes: the duty-switch features block (72 checks), `tests/doc_claims.py` (449), `tests/structure.py`, `tests/block_duty.py` (168). Golden drift is part of the scoped run, and `tests/golden.py` and `tests/env_drift.py` passed there.

## Unpinned sites

- custom_components/heatpump_optimizer/duty_switch.py:672 RETURN_DEL (`solve_fields`): killed by `tests/block_duty.py` in the diff-mutant run above; the pin is mutation-autofix's.
- custom_components/heatpump_optimizer/duty_switch.py:681 RETURN_DEL (`solved_fields`): killed by `tests/block_duty.py` in the same run; the pin is mutation-autofix's.
- custom_components/heatpump_optimizer/coordinator.py:6155 STMT_DEL and custom_components/heatpump_optimizer/coordinator.py:11050 STMT_DEL: these survive prepr's `MUTANT_CMD` (`tests/block_duty.py`, which does not import the coordinator). Both are killed by the features block named under MD, through `mutant_run.py --path custom_components/heatpump_optimizer/coordinator.py`. Its source check reads both lines. The pin is mutation-autofix's.

## Red checks

- `tests / mutation` (predicted by `tools/pr/ci_predict.py`, not yet run): the two `RETURN_DEL` sites above are killed but have no ledger pin yet. The cheaper detector already exists and ran: `prepr.sh` step 7d and `ci_predict.py` name both sites locally, at no extra standing cost. The repair is `mutation-autofix`'s `--pin-killed` commit (`ci-autofix.md`), which a fixer does not duplicate. No countermeasure is owed.

## Forward-carry

none

## Friction

none
