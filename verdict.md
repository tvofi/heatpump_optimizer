Fix review: merge 1d64b7fbfd4e596e8408f60dd902849c3da48ec7

bus-nonce: fc82353f0ed4787c0ed3a0484bed2aaf
pending-ci: gate

## Scope

Round: first round at this head. The review packet reads `Review scope: full (first round: no --reviewed-head)`, so this is a full review, not a delta. Reviewed in detached worktrees at the head 1d64b7fbfd4e596e8408f60dd902849c3da48ec7 and the merge base b34a7a2386fce8a0d095fdcbfb2768c8f36d2356 (`git merge-base origin/main <head>`; origin/main at 456613c0cf). `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current.

## Evidence

- Merge: `git merge-tree --write-tree origin/main 1d64b7fb` exits 0, with no conflict.
- VERSION, the manifest version, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` are untouched (the three-dot diff stat over them is empty). The claim files are byte-identical, and no golden fixture is in the diff. The golden drift check is cited from CI's `gate`, not re-run here.
- Body head: `## Head` names 1d64b7fbfd4e596e8408f60dd902849c3da48ec7, the head measured here.
- The new checks at the head (`ev/blocks-head.txt`, `tools/audit/seat/features_block.py` with the `_r11ar_` plant as prelude, `ev/blocks.sh`, `ev/mkprelude.sh`):
  - block C+A (from the release plant through `# ---- B14`): `ALL 101 FEATURES BLOCK PASSED`
  - block B+G: `ALL 26 FEATURES BLOCK PASSED`
  - `tests/features_plan.py`: `ALL 34 FEATURE CHECKS (PLAN SEAM) PASSED`
  - the G5 disinfection block: `ALL 34 FEATURES BLOCK PASSED`
  - the `#2261` .. `the other direction` region (the step tick's guard checks): `ALL 124 FEATURES BLOCK PASSED`
- Full revert (`ev/revert-to-base.txt`): with production at the merge base and the head's tests, C+A reads 10 of 101 FAILED, B+G 12 of 26 FAILED and the step-tick region 1 of 124 FAILED. `features_plan.py` and G5 raise. Production was restored, and `git status` shows it clean.
- Targeted mutants, one production line each at the head, restored after each (`ev/mutants.py`, `ev/mutrun.py`, `ev/mutants.txt`, `ev/mutants-rerun.txt`; restore check `clean`):
  - Named in the body and killed:
    - M01, `_command_frequency`'s rate-limit return -> `False`: `D16-s2-01 (note 9)` fails.
    - M09, `_covering_step`'s power-schedule bound -> `return i`: `IndexError: list index out of range`, as the body states.
  - Also killed:
    - M02 and M03, the frequency and valve `delivers_to` checks: the P11 freq and valve arms fail.
    - M04, the frequency `on_entity_grid`: D16-s1-01 and note 7 fail.
    - M05, the ECL110 boundary dedupe: the plan-seam boundary check fails.
    - M06, the `finally`'s `async_follow_missed` guard -> `if False:`: 3 G5 checks fail, the three the body names.
    - M07, `or held.step_pending` dropped: note 9 fails.
    - M08, the re-cut: 5 fail.
    - M10, the transition always publishes: 2 fail.
    - M11, the nudge set to 0: the stale-step null fails.
    - M12, the tail's follower call: D16-s2-02 fails.
    - M14, `delivers_to` lets an unavailable entity through: 4 fail.
    - M15, the tick's lock check: invariant 7 fails.
    - M16, `_kept`'s window: D16-s2-04 fails.
    - M17, `_dhw_gate_c`'s min: D16-s1-02 fails.
    - M18, `_boost_live` -> False: D16-s1-03 fails.
    - M19, the lead-mode record drop: D16-s2-03 fails.
    - M22, `async_follow_missed`'s `followed` check: the follower-once check fails.
  - Survived: M13, M20 and M21 (under `## Findings`).
- M13 (`on_entity_grid`'s maximum clamp -> `pass`) survives every block above: the frequency target is already `np.clip`ped to the entity's range, and the Fix is bounded by `setpoint_check`'s `grid.bounded`. The ledger row `tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json` names `tests/features.py` (main's `write_setpoint` checks, re-keyed here) as its killer. Not re-derived: whole `features.py` was not run. The authority is CI's `tests / mutation`.
- Finder harnesses, the same command at both ends (`ev/harness2-base.txt`, `ev/harness2-head.txt`; the `dev/audit/harnesses/r11_*.py` launchers are the fixer's, run from the head against each end's production):
  - `cells.py --no-gates`: clause_grid 50 -> 0, cold_tank_charge 2 -> 0, boost_indoor_between 2 -> 0, unavailable_recorded 5 -> 0 (`ev/harness-base.txt`, `ev/harness-head.txt`).
  - `repairs_surfaces.py`: bad_fix_writes 0 at both ends here (the body's 8 -> 0 is at its older base). The new check D12-s3-02 still fails at merge-base production (`ev/revert-to-base.txt`).
  - Ported `timing.py`: mqtt_displace 0.5732 -> 0, curve_offset 0.4644 -> 0, frequency 0.4297 -> 0.1316. `--no-switch` gives the same three and stale_share_supply 0.7490 at both. `--phases 1`: 0.5020 -> 0, 0.4462 -> 0, 0.2000 -> 0.1000.
  - Ported `disinfect.py`: on_in_window 0 -> 30, on_outside 30 -> 0, long_on_in_window 59 -> 90, null_on_minutes 0 at both.
  - Ported `effect.py`: lift 8 starts 30 -> 3, lift 10 starts 38 -> 6, and the null at lift 5 reads 0 at both.
  - `r11_full_draw_lift.py`: contradictions 210 -> 0 of 1170. The finder's `probe_full_draw.py` reads 210 at the base and raises `AttributeError: ... no attribute 'state'` at the head, as disclosed.
  - `r11_actuation_lost_writes.py`: set_pump, frequency and valve 1/1/1 -> 0/0/0.
  - Peak guard: release_publishes_other_step 1 -> 0. `--at 5` and `--recut` read 0 at both.
  - `m6_restore.py`: every null_unrestored_* reads 0 at both ends.
- The finder's unported `timing.py` at the head reads stale mqtt_displace and curve_offset 1.0000. The rig calls `_apply_action`, `_command_frequency` and `_async_drive_pumps` by name, and the publish moved from `_apply_action` into `_async_step_tail`, which production's `_actuate_plan` runs and the rig does not. So the 1.0 reads the rig, not the tree. The port is the fixer's instrument. It is disclosed as the builder's, and it is in the tree at `dev/audit/harnesses/r11_actuation_ported.py`.
- Class enumeration, the design's rules at the head (`ev/enumeration-head.txt`):
  - `tools/audit/enumerate.py d16-writes` returns 8 `write` sites, matching the design's covered and boundary-driven list (`_command_frequency`, `_write`, `write_setpoint`, both `publish_ecl110_topics`, `circulation._send`, `_disinfection_switch`, `_send_supply`).
  - The arming rule returns 2 sites, as the design lists.
  - The D16-s1-05 records rule: each recording send reads `delivers_to` first (`pump_arbiter.py:1582`, `coordinator.py:7713`, `coordinator.py:10785`, `circulation.py:58`).
  - The D12-s3-02 rule: every `write_setpoint` path now clamps through `on_entity_grid`.
  - No unenumerated seam was found.
- Step 16 (new refusals on actuator writes):
  - `delivers_to`'s refusal ends when the entity is available again, driven by the P11 checks for freq, valve and pump (unavailable, then available, then delivered once).
  - The ECL110 boundary dedupe ends at any change; its null controls publish.
  - The tick's lock refusal ends at the next minute (invariant 7 check).
  - The step half's gate refusal (mode, stale plan, experiment) ends with a fresh plan or a plan mode, the cycle's own path.
  - None needs a person at the pump.
- Structure: `tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (`ev/structure-head.txt`).
- Architecture score: `tools/audit/archscore/score.py --diff b34a7a2386` prints `Architecture score: dS +0.0011 IMPROVES` (`coord_footprint 2533 -> 2531`) (`ev/archscore-head.txt`).
- Raises, judged under mandate 6893738184 (scope `all`):
  - `class_excess_loc` 17187 -> 17201 and `max_class_loc` 7754 -> 7767 are the coordinator's new `_cycle_on`, `_cut_action`, `_overlay_boost`, `_async_step_tail` and the `finally` guard (`ev/coord.diff`).
  - `features_frozen_budgets.json` `lines` 105810 -> 106833.
  - Hunted payment: moving `_async_step_tail` or `_cut_action` to module functions taking the coordinator would lower the class count with the same coupling. That would be gaming, not an improvement, so it is not owed.
  - The plant extraction that would pay the frozen file is R11-ARBITER-PLANT's designed group. Its roster brief is on `origin/handoff/audit-r11-roster` c67a91412b and states its measurement and a re-measure instruction.
  - `module_excess_loc` 21598 -> 21585 is earned. `arbiter_record.py` (214 lines) imports no coordinator, and `pump_arbiter.py` is 2363 -> 2335.
- Red checks: the owed set is `merge_train.py owed-reds` (`ev/owed-reds.txt`). `tests / nightly-status` is red in the packet's digest and is outside that set, so it is unowed. `budget-raise-gate` is red by construction, as the body's `## Red checks` answers.
- Carry audit: `carry_audit.py --roster-ref origin/handoff/audit-r11-roster check --body <PR body> --comments <this verdict>` exits 0 with `12 routed, 0 unrouted, 0 bad destination(s)` (`ev/carry_audit.txt`). `#3755` is owned on the round's roster branch by R11-D3-PINS-actuation, the not-started tests-only pins group for this seam (issues 3755 and 3915). Read without `--roster-ref`, the tool falls back to origin/main's roster file, where #3755's owner is R11-SEAM-tests at `carries-open`, and refuses the destination (rc 1).
- Locks: `tail_lock` is taken at `coordinator.py:6139` and `coordinator.py:6148` and at `pump_arbiter.py:2082` and `pump_arbiter.py:2125`. No path re-enters it: the peak-guard transition is `_spawn`ed, and `async_follow` takes no lock.

## Findings

- Residual: M20 survives every block above and the G5 and step-tick regions. The mutant removes the cycle's `async with pump_arbiter.state_for(self).tail_lock:` around `_async_step_tail()` in `_actuate_plan` (`coordinator.py:6148`, replaced by `if True:`). Design invariant 7 (one tail at a time) is pinned only on the tick's side, where a tick fired while the lock is held writes nothing. No check shows that the cycle holds the lock while its tail runs. The line is correct at the head, but it is unpinned. Control: the M20 mutant in `ev/mutants.py`, which must fail a new check and passes all today. Carry: #3755
- Residual: M21 survives. It removes `not inp.entry_released and` from `_step_writes`' `run = ...` (`pump_arbiter.py`). The ledger's BOOLOP row `_step_writes.BOOLOP.fd75e932` is killed, but deleting the conjunct is not. It may be equivalent: release drops the tick, and `step_transition` is the only other caller. That is unmeasured. Control: the M21 mutant in `ev/mutants.py`. Carry: #3755
- Residual: design item 6, the supply switch's unavailable row, is reported unmeasured in the body (`cells.py` drives no unavailable supply switch). I read the code and did not measure it. `switch_supply` keeps no write record, and the cycle calls `_write_supply` every interval. So a supply write that Home Assistant drops at an unavailable switch is re-sent at the next cycle, at most one interval late, and is not lost. Carry: dismissed: re-sent by the next cycle (switch_supply keeps no record); a reviewer's code reading, not a measurement

## Notes

- Note: figure: `## Figures` reads against an older base (f52e700df1/3153a635b4). At this merge base b34a7a2386, these figures differ from the body:
  - `stale_share_frequency` reads 0.4297 -> 0.1316 (the body says 0.4480 -> 0.1526).
  - `cell3530_record_wrong_mode_at_on` reads 0 -> 0 on the default arm (the body says 1 -> 0). On `--no-switch` it reads 1 -> 1, with null 1, a harness limit: no switch-on happens.
  - Lift-8 starts read 30 -> 3 (the body says 30 -> 4).
  - `bad_fix_writes` reads 0 -> 0 (the body says 8 -> 0).
  - Every direction holds, and the block checks for D16-s2-03 and D12-s3-02 still fail at merge-base production.
- Note: figure: the `features.py` counts (6244, 2766) and the scoped-gate lines in `## Figures` were not re-derived here. CI's `gate` and `tests / fast` at this head are the authority.
