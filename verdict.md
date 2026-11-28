Fix review: blocked ee74700629be974adc8a0906b6e3e85e1825ae2f tests-red: tests/entities.py's features freeze refuses this PR's new tests/features.py span at the head; and pump_arbiter.py:2104's released-entry guard is unpinned (mutant M14 survives the suite)

bus-nonce: 5d1e4c196b0bbe422ab3c77638777003

Round: first (review_packet: `Review scope: full (first round: no --reviewed-head)`).

## Block

- The `tests/features.py` freeze refuses the head. Main's R11-OWNER-FEATURES-SPLIT freeze (62d50e9990, re-recorded at 94d05d861c, both in the merge base) arrived with the main merges after the body's last entities.py run (a15a05b799 / bb021c2880).
  - `python3 dev/audit/harnesses/features_freeze.py --check` at the head: `FEATURES FREEZE: REFUSED (2 refusal(s))` (`ev/features_freeze-head.txt`).
    - `span: tests/features.py has span 'R11 seam actuation writes — the added write rails, each driven at its own branch', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script`.
    - `lines: tests/features.py has 106450 lines, above the 104695 ... records`.
  - `tests/entities.py` carries the check. Run at the head (the M14 run below; the freeze reads only test text, which M14 does not touch): `5 of 2801 ENTITY CHECKS FAILED`, rc 1. The 5 are the freeze check and its 4 controls (`ev/M14-entities-summary.txt`).
  - The span refusal is this PR's own: the merge base reads 1 refusal, lines only (`ev/features_freeze-base.txt`).
  - Repair: the freeze's rule, which is to move this PR's added checks to a seam script (`--seam` names its home), not to re-record the manifest.
- `custom_components/heatpump_optimizer/pump_arbiter.py:2104` (added by this PR, 2536f36b3e): `run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None`. Mutant M14 deletes the `not inp.entry_released and` conjunct. Nothing kills it:
  - `PYTHONPATH=tests/hastub python3 tests/features.py` under M14: `ALL 6399 FEATURE CHECKS PASSED`, rc 0 (`ev/M14-features-full.txt`).
  - Under M14, tests/cycle_lane.py, block_duty.py, guard_pins.py and finite_boundary.py each exit rc 0 (`ev/M14-*.txt`). tests/entities.py fails only its 5 freeze checks, which fail unmutated too (above).
  - The PR's four blocks (A, B, C, G with the release block's prelude) and the G5 block pass under M14, and so does the `# --- #2261` .. `# --- R10-CEILING-PROBE` region (285 checks). That region's "the step tick writes nothing at a boundary under a released entry" counts switch calls only, and this tail writes no switch.
  - CI's operator set misses this mutant. The ledger's BOOLOP pin on the same line (`_step_writes.BOOLOP.fd75e932`, `and` -> `or`) is killed by the gate checks, not by the released conjunct. `## Unpinned sites` does not list the site.
- The guard is reachable, so the mutant is not an equivalent. `HeatPumpOptimizerCoordinator.async_shutdown` sets `self._entry_released = True`, then awaits `super().async_shutdown()` and `self._legionella.async_release_switch()` before `pump_arbiter.release(self)` drops the minute tick (`coordinator.py` around 6600). A tick that fires in that window reaches `_step_writes` with `entry_released` True.
- Reviewer's probe (built by the reviewer, not the finder; `ev/reviewer-probe.diff`, appended to block B on the r11ar plant). It runs the cycle at minute 1, sets `c._entry_released = True`, then runs the production `supply_tick` at minute 16.
  - At the head: `ok REVIEWER PROBE: a boundary tick on a released entry writes nothing` (`ev/probe-head.txt`).
  - Under M14: `FAIL`. The released entry publishes `ecl110/displace/set` 6 and `ecl110/command`, and writes `number.offset` 3 and further numbers (`ev/probe-M14.txt`).
  - This is the actuation a released entry must decline (#237, `_release_registrations`' docstring).
- Repair: pin the conjunct with a check that drives a boundary tick (and `step_transition`) on a released entry with non-switch writers configured. Either the probe above, or the region check counting every domain.

## Findings

- Note: main-red: at the merge base 83cb59373f (= origin/main at review time), `features_freeze.py --check` already refuses on `lines` (105273 > 104695), so main's own `tests/entities.py` freeze check reads red. This PR's growth adds to that refusal but did not cause it. Carry: dismissed: main's own red, outside this PR's diff, for the orchestrator who owns main's lanes
- Note: figure: the body's `repairs_surfaces.py: bad_fix_writes 8 -> 0` does not reproduce against the current merge base 83cb59373f, where it reads `bad_fix_writes=0` at both ends: main's writes already land on 55 for the capped cells. At this base the diff moves only the notice's issue data, `'value': 60.0` -> `55.0` on the 8 capped cells (`ev/harness-base/repairs.txt`, `ev/harness-head/repairs.txt`). Carry: dismissed: paperwork; the body's figure was taken against f52e700df1 and the re-measurement is recorded here
- Note: carry-missing: not carried to R11-ARCH-fabric-learner. Carry 3 (the sweep origin in `pump_arbiter.pass_origin`) is routed only in this PR's body ("for the relay to land"). `git grep -i 'pass_origin\|r10-draw-map-evidence-b'` over `dev/programme` on origin/handoff/audit-r11-roster finds no carry naming it. Carry: dismissed: the orchestrator lands the relay to R11-ARCH-fabric-learner (inbox NOTE 5), which this seat cannot write
- Note: design-departure: the approved design 28bedac8a6 section "Unavailable (D16-s1-05)" has `FakeServices.async_call` (`tests/harness.py`) drop a call to an `unavailable` entity, pinned by a `tests/ha_contract.py` row. The body declines it and raises it for a ruling.
  - The production refusal is pinned: M08, `delivers_to` dropping its `unavailable` test, fails 4 checks in block A/C, including the three P11 "delivered once the entity is available again" arms.
  - `r11_actuation_lost_writes.py` measures 1/1/1 -> 0/0/0 under `--double ha`.
  - Writers without `delivers_to` keep the double's fidelity gap the design closed: the supply switch, `legionella._drive_switch`, the `early_cutoff` writes and `off_restore.async_restore`, all flagged at both ends by `p11_write_records.py`, 18 of 19 seams. This is not a block (C5: the production code is pinned; the departure is a test double), and the orchestrator owns the ruling. Carry: dismissed: pending the orchestrator's ruling the body requests on its own group's design; the reviewer reads the decline as sound for production and the stub gap as harness fidelity only

## Evidence

- Head reviewed: ee74700629be974adc8a0906b6e3e85e1825ae2f (`ev/HEAD.txt`), the PR head at dispatch and in the body's `## Head`. Merge base with origin/main: 83cb59373f5d7dfb95e44096094beed13caea606.
- `git diff $(git merge-base origin/main H)...origin/main -- dev/governance/roles/`: empty, so the contract is current.
- `git merge-tree --write-tree origin/main ee74700629`: exit 0, tree da8946e1df. No conflict.
- VERSION, the manifest and RELEASE_NOTES.md are untouched. `git diff MB...H -- tests/golden` is empty.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 83cb59373f` at the head: `NO UNCLAIMED DRIFT: 56 scenario(s) checked`, `NO STALE FIXTURE: 56 committed fixture(s)`. No claim file in the diff.
- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). Budgets moved: class_excess_loc 17191 -> 17205, max_class_loc 7753 -> 7766 (raise), module_excess_loc 21590 -> 21580, seam_cut_total 413 -> 412.
- `python3 tools/audit/archscore/score.py --diff 83cb59373f`: `Architecture score: dS +0.0011 IMPROVES` (coord_footprint 2533 -> 2531), matching the body.
- Raise (step 14):
  - The +13 lines in `HeatPumpOptimizerCoordinator` are `_cut_action`, `_overlay_boost`, `_cycle_on`, `_async_step_tail` and the `finally` guard, less the deleted body of `_async_peak_guard_transition`.
  - Payments judged: the `FollowerCycle` placement and the `arbiter_record.py` extraction.
  - Payment hunted: `_async_step_tail` as a module function of `pump_arbiter` taking `coord`. It reads five coordinator privates and would land in a module already over its line limit (`module_excess_loc`), so it is not a payment that improves the architecture.
  - No missed payment found. The raise's approval is the budget-raise gate's, behind this verdict.
- Finder harnesses, the same command at both ends, base production in `/tmp/claude-0/wt-base`, the head's ports by absolute path (`ev/harness-base/`, `ev/harness-head/`, `ev/harn.sh`):
  - `cells.py --no-gates`: clause_grid 50 -> 0, failing_rows 50 -> 0, cold_tank_charge 2 -> 0, boost_indoor_between 2 -> 0, unavailable_recorded 5 -> 0.
  - `timing.py` (ported): mqtt_displace 0.5732 -> 0, curve_offset 0.4644 -> 0, frequency 0.4480 -> 0.1526, cell3530_record_wrong_mode_at_on 1 -> 0 (null arm 0 both). `--no-switch`: supply 0.7490 both. `--phases 1`: mqtt 0.5020 -> 0, curve 0.4462 -> 0, frequency 0.2000 -> 0.1000.
  - `disinfect.py`: on_in_window 0 -> 30, on_outside 30 -> 0, long_on_in_window 59 -> 90, null_on_minutes 0 both.
  - `effect.py`: k8 starts 30 -> 4, k10 38 -> 6; null share 0.6336 both.
  - `probe_peak_guard.py`: published 4 -> 6, release_publishes_other_step 1 -> 0.
  - `m6_restore.py`: unrestored_duty_change 7 and 7, disinfecting 7 and 7, every null 0.
  - `r11_full_draw_lift.py`: contradictions 210 -> 0 of 1170.
  - `r11_actuation_lost_writes.py`: 1/1/1 -> 0/0/0; `--double fake` 0/0/0 both.
  - Every figure matches the body except the repairs one under `## Findings`.
- Class enumerators named by the issues (#3764, #3800), run at both ends:
  - `sweep/N-stale-step-actuation/harness/enumerate.py`: seams 22 -> 23 (`_cut_action` added). Every one of #3764's 7 judged instances is in the diff.
  - `sweep/P11/D14/sweep-P11/p11_write_records.py`: seams 19, flagged 18 at both ends. It is syntactic and does not read the `delivers_to` guard. #3800's 3 judged instances (`_write`, `_async_set_pump`, `_command_frequency`) are in the diff, plus the valve and circulation.
  - #3783's other seams (config flow, services.yaml, card) belong to D14-s1-01, and this PR does not close #3783.
- Targeted mutants at the head, each restored. Runs use `tools/audit/seat/features_block.py` with emitted preludes over blocks CA (release block through A, 100 checks), B (16), G (10) and G5 (34); unmutated, all pass (`ev/m0.*.txt`, `ev/mutants-blocks.log`, `ev/mutants.py`, `ev/blocks.sh`):
  - M01 `_command_frequency` rate-limit return -> False: B fails 1 (note 9). Killed.
  - M02 `_covering_step` length bound dropped: blocks pass. The region run raises `IndexError: list index out of range` (`ev/region.M02.txt`). Killed.
  - M03 `async_follow_missed` `if not self.followed` -> `if True`: G5 fails 1. Killed.
  - M04 `finally` `if not self._entry_released` -> `if False`: G5 fails 3. Killed.
  - M05 `supply_tick` lock check off: B fails 1 (invariant 7). Killed.
  - M06 `_dhw_gate_c` -> `DHW_GATE_C`: CA fails 1 (D16-s1-02). Killed.
  - M07 `_boost_live` without the space boost: CA fails 1 (D16-s1-03). Killed.
  - M08 `delivers_to` without the `unavailable` test: CA fails 4. Killed.
  - M09 `on_entity_grid` high clamp off: the blocks pass. CI's ledger pins it (`on_entity_grid.GUARD_OFF.abb390ec`, killed by tests/features.py, 5 failed). Not re-run in full here.
  - M10 `step_gate` without `_covering_step`: region `IndexError`. Killed.
  - M11 `_step_writes` re-cut off: B fails 3, G fails 2. Killed.
  - M12 `_supply_half` released check: the line predates this PR (aa5e3864a0, blame), so it is out of the diff.
  - M13 `step_transition` always publishes: B fails 1 (peak guard stale step). Killed.
  - M14: the block above.
- CI (`merge_train.py classify ee74700629 --pr 3897`, polled 22:37 onward at about 70 s intervals): WAIT throughout (`ev/classify.log`; last line in that file). The packet's digest showed `budget-raise-gate` failure (the raise awaiting approval) and `tests / nightly-status` failure. `nightly-status` is outside the `owed-reds` set, so it owes no answer.
- The body's `## Red checks` answers budget-raise-gate, governance / instrument-self-tests (an earlier head) and tests / mutation.
