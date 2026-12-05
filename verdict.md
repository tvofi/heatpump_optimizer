Fix review: merge d5176676feb593318a957b985be1968d9454e775

bus-nonce: 5ad0a6e4f968d21af33f934307500fba

## Scope

Round 2, a delta over the reviewed head 0ba97e6861286fc2e341cd9642c88ce729d9fc0a. `git diff 0ba97e6861 d5176676fe --stat` touches `tests/features.py` only (15 insertions, 16 deletions). The production line in `custom_components/heatpump_optimizer/coordinator.py` has not changed since the last review, so the scope is not widened.

## Previous finding

- Resolved: `class-open: axis d12 unenumerated (e.g. dhw_probe_non_combi)`. The eleven listed rows are now the full product two-tank x combi x buffer probe (unmapped/ok/unavailable) x hot-water probe (unmapped/ok/unavailable) x plan seed (present/absent), 72 cells. The check asserts `len(_r11wp_cells) == 72`. The separate-DHW-tank row is now cells 3/4 (single-tank) and 39/40 (two-tank). The mutant `combi_true` that survived last round is killed: `1 of 8 FEATURES BLOCK FAILED`, with 8 cells red (4 single-tank and 4 two-tank), as the body states.
- I derived each quadrant's expected string from `tank_levels`/`combi_tank_seed`/`_seed_store` myself and did not take it from the fixer's table: `------BBBBBB------`, `--DD--BBBBBB--DD--`, `S-S-S-BBBBBBS-S-S-`, `S-DDS-BBBBBBS-DDS-`. All four match the literals in `_r11wp_grid`. The rig (`_r10bo_run`) maps a probe only when it is given (`probe is not None`), so the "unmapped" axis value really leaves the probe unmapped.

## Evidence

- RESULT classify: `GREEN d5176676feb593318a957b985be1968d9454e775 pending: none red: none` (rc 0, ev/classify.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main d5176676fe` rc 0, no conflict. The roles drift since the merge base is empty.
- RESULT killing block at head: `ALL 8 FEATURES BLOCK PASSED` (ev/block_head.txt).
- RESULT mutants (ev/mutants.txt), each applied by hand to the head and then restored: revert 2 of 8 failed (matches the body's fix-reverted claim); combi_true 1 of 8; combi_off 1; args_swapped 2; two_tank_gate_off 1; two_tank_gate_always 2; dhw_index 2; combi_seed_planless 1; combi_seed_dhw_trajectory 1; combi_hot_water_first 1. Two mutants are the reviewer's own and are not in the body: now_none_plan (the level forced to None unless the buffer reads), 1 of 8; and current_state_twotank (the old `_current_state` level kept under two-tank), 1 of 8. All 12 were killed by the 72-cell matrix check.
- RESULT vacuous_probe (round note): `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT features_freeze `HOLDS (0 refusal(s))`; structure `STRUCTURE RATCHET PASSED`; `tests/features.py` 106451 lines, matching the body (ev/cheap.txt).
- RESULT D12 (owner order): the axes the changed line reaches (two-tank, combi, buffer probe, hot-water probe, plan seed) are fully enumerated and tested. The body places the axes not reached (valve, emitters, zones, cooling, control surface, other secondary heat) outside the changed line. `hp_tank_temp` has a single reader, `external_heat.py`. Furnace-off, detection-off and no-wood-probes are covered by the unchanged gated-off check.
- Not run: the full `tests/features.py`, the scoped gate and the mutation table. CI's heavy runs are cited instead, and CI is green at this head. `cloud-setup.sh --kernels` was not run: the delta is test-only and the block does not depend on a solve float. The finder's harness was not re-run in this round: production is unchanged since 0ba97e6861, where the previous verdict matched its head figures.
- The mutant runner (`mut.sh`, out of tree) is the reviewer's instrument, not the finder's.
- Red checks: none. No owed red.
