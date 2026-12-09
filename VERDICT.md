Fix review: blocked 7563aa462948c488f2b16f84723e19ef78ea763c mutation-vacuous: thermal_model.py two-zone emitter ledger drops src_rad+src_floor and every check stays green

bus-nonce: 70993661efdd26312e6fe04dfc883035

## Block

- Surviving mutant on a line this diff adds: in `custom_components/heatpump_optimizer/thermal_model.py` (two-zone throttled branch, `_simulate_step_two_zone`), `self._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours` mutated to `(q_rad_from_buf + q_floor_from_buf) * dt_hours`. Result: `tests/features_model.py` green, `tests/config_flow_steps.py` green (`ev/mutants.txt`, row `TWOZONE_SRC_LEDGER`; driver `ev/mut.py`).
- The mutant is not equivalent. The pinning check, `hybrid source on, two zones` (`tests/features_model.py:1757-1768`), reads both the unforced mean `_m0` and the forced mean `_m1` from `_step_emitter_kwh`, the same ledger the mutant redefines. It then asserts `_m1 == 0.6*_m0` and `0 < _src1`. Under the mutant the check still passes with `_src1 > 0`. So the store's share alone equals the metered kW, and store + source = metered + `_src1` > metered: a hybrid two-zone install over-delivers by the source's kW on every metered replay step. The check's label says "the store's and the source's heat sum to the metered mean", but it never compares an independent total, such as the store law's delivery plus `_step_source_kw`, against `house_heat_kw`.
- The body's D12 row "hybrid source on, one and two zones | store + source = metered mean" is claimed pinned by this check. For two zones it is not: the row's own perturbation (dropping the source from the node's sum) does not move it. Killing check owed: assert the forced pass's `q_rad + q_floor` (from the state, or the store law's delivery) plus `_step_source_kw` against `house_heat_kw`, independently of `_step_emitter_kwh`, and show it red under this mutant.

## Findings

- `coordinator.py:6639` cooling argument to `observe_water`: the dropped argument survives every script I ran (`COOLING_ARG` in `ev/mutants.txt`), as the body discloses. The body routes it `Carry: R11-OWNER-FLOW-METER-HEAT-P2`, an own-group carry on a group whose PR is open, which names neither `fixer.md` exception. It returns to the fixer with this block: a killing check, or a survivor_triage with its reason. Carry: dismissed: returned to the fixer with this block, settled in the re-cut of #4200
- The two "(g)" departures (the pairing rule and the heat-counter row) are pending orchestrator confirmation. They are routed own-group as well; the orchestrator rules on them before re-dispatch. Carry: dismissed: orchestrator ruling owed on this PR before re-dispatch, not a stage carry

## Evidence

- RESULT mutants (my own 24, `ev/mutants.txt`): 22 killed by `tests/features_model.py` and/or `tests/config_flow_steps.py`, including CAP_ZERO, NO_PRODUCT, DIRECT_SLAB_GUARD, SINGLE_LEDGER, FLOOR_FACTOR, RAD_FACTOR, LIFT_FACTOR, SRC_SINGLE_FACTOR, FACTOR_LEAK, BOOK_RELAX, BOOK_NONE, DRIVE_UNMEASURED, ROLLOUT_FLAG_OFF, RUN_FLOOR, PAGE_DROP, REFUSE_PROBES, REPLAY_HOUSE, FABRIC_HOUSE, SLAB_HOUSE, OBSERVE_HOUSE, SUGGEST_OFF and UNCONV_FLAG. 2 survived: TWOZONE_SRC_LEDGER (the block) and COOLING_ARG (disclosed). `dev/audit/harnesses/r11_sysid_measured_heat.py` exits 0 on every run (a reporter, not a check), so its `sy=green` column is no evidence.
- RESULT kernels: `cloud-setup.sh --kernels` over `tests/features_model.py` at the head printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_fm.txt`).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (25 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`). Line reverts cannot draw a partial edit of an added line, which is how the block's mutant escapes it.
- RESULT null control: `env_drift.py --all d6da72aa8c` prints `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`. The only claim is `config_flow` (`ev/env_drift.txt`).
- RESULT VERSION, manifest and RELEASE_NOTES.md: untouched in the three-dot diff from the merge base d6da72aa8c.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0, a clean merge (`ev/merge_tree.txt`).
- RESULT raise figures re-derived: the module line deltas over the 2000-line limit are thermal_model +10, sysid +24, config_flow +4, coordinator +8 and const +9, which sum to 55 and match `module_excess_loc` +55. The payments were not judged further at a blocked head.
- RESULT the head check: `tests/features_model.py` reads `ALL 147 FEATURE CHECKS (MODEL SEAM) PASSED` and `tests/config_flow_steps.py` reads `ALL 779 checks PASSED`.
- CI at this head: `merge_train.py classify` was still WAIT at the last poll (`ev/classify.log`). `budget-raise-gate` and `nightly-status` are red, and neither is in the owed-reds set. This round is 1.
