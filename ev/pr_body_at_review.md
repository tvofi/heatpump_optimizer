Mutation-test debt for `custom_components/heatpump_optimizer/optimizer.py` (R11-MUTPIN-optimizer), on the approved design at `9795838cf4e56bcf11bad19a1d7f0475798702bd`. Kill rate **69/93** sites in scope killed and pinned; **23** sites under **20** anchors triaged `equivalent`, **1** (`_optimize_with_dhw CMP_BOUND f3bd0f4a`) killed by main's existing `_pin_deb28126` (one of the 24, `_price_ranked_start`'s `dt < 0` twin, is killed by the existing check 01e740ed but shares its anchor with two equivalent twins, and a ledger disposition covers a whole anchor); **0** gap. Sites in scope = the merge base's `UNPINNED` optimizer.py rows of `tests/mutation_table.py --list` over every listed operator (93 sites, 86 anchors): the box's 1 drained kill plus its 92 survivors. The merge base `578ebe43c3` has optimizer.py byte-identical to the design's base `0dca3ae4` (`git diff --stat 0dca3ae4 578ebe43 -- custom_components/heatpump_optimizer/optimizer.py` prints nothing), every box survivor's anchor and `old` text still match, so no site moved out of scope and no other PR pinned one. The survivor register `tests/mutation_survivors.json` holds 19 optimizer.py rows (the brief lists 18; the design's extra `_optimize_with_dhw CMP_BOUND ac159d7b` is the 19th), every one an anchor of this set; the register is the nightly writer's, so this diff leaves it alone.

No production line changes. The change set: `tests/guard_pins.py` gains the `R11-MUTPIN-optimizer` block (62 checks, 0.6 s together, each docstring naming its anchor digest), 64 hand-written `killed_by` rows (12 of the 65 `killed_by` rows, the drained one among them, are also on main from its own pins and nightly record, so against main the diff adds 53), the drained `_pin_on_power CLAMP_DROP 65c77e76` row (written by `mutation_table.apply_drained(<seats/optimizer of c1ff40c588>, HEAD, drain_changed(...))`, which returned `changed`), and 20 hand-written `survivor_triage` `equivalent` rows whose reasons give each site's argument. The `killed_by` rows are written by hand from the proof below: `--anchor` records nothing.

Probe sites (design step P), and what decided each:
- `classify_space_steps GUARD_OFF 6db9f7d9` -> equivalent: the check `classify_space_steps(empty, n_steps=0) == []` survives the mutant (both runs below), so the guard only skips work.
- `_solve_space CLAMP_DROP e843c472` (2 twins) -> equivalent: the line's result feeds only `_seed_pinned_guess`, which clamps each step into `_space_scope`'s bounds, all inside `[0, min(p_max, headroom_i)]` (headroom is `max(0, avail * p_max - dhw)` with `avail` clipped to [0, 1] by `duty_legs.availability`).
- `_optimize_space_only CLAMP_DROP e50408a5` -> killed: `_seed_pinned_guess` clamps to `[0, cap]`, not `[p_min, p_max]`, so with `min_electrical_power` 2 kW a 0.2-weighted step starts at 1.2 kW under the mutant; the check reads the start handed to `_space_only_starts`.
- `_optimize_with_dhw CMP_BOUND ac159d7b` / `24899d07` -> killed: a total cap of 0.1 kW makes `DhwPlanner` run every block at exactly its 0.1 kW floor (`p_dhw_run = max(0.1, min(..., cap))`), which `dhw_planner.py` documents as an infeasibility, not a plan; the shipped `> 0.1` keeps those blocks out of `dhw_planned_heating_hours` and `dhw_preheat_hours`, and the checks pin that, against the uncapped plan's real block as the null.

Departures from the design's per-site plan, each measured: 3515/3516 are the `refill` arm of `_terminal_row_cost.row_cost` (the design's fixture reaches the unrefilled arm), so their checks pass a part-load refill; 6082's fixture starts at 02:00, ahead of the 06:00 window (from 06:00 every capped block is inside it and the mutant survived the first cut); `_price_ranked_start CMP_BOUND fc7a9935` is one anchor holding the design's two equivalent twins and its killed one, so the anchor is triaged and the reason names the killing check. The design's synthetic `_lbfgsb_restart` check for the CONST site is not added: the existing `3067ff76` already kills the value that mutant means (merge-base run), and a second check of the same threshold pins nothing new.

The CONST site `<module> CONST 51d622d2`: the inventory's mutant text is `_LBFGSB_RESTART_KEEP_REL = 4e-05e-5`, which does not compile (the operator's `_NUM` pattern matches the mantissa `2` of `2e-5` and doubles it in place), so any importing driver goes red on it. The value it means, `4e-05`, is driven as its own spec mutant (`L1838_CONST_51d622d2_semantic`) and is killed at head and base by the existing check `3067ff76`; the anchor's row records that. The box reported this site alive; why it did not read the red was not measured here (see Friction).

D12 combination matrix (design's, each row's behaviour tested by the named check): buffer store present (`d9b2b8a5`, smart-write valve, 750 L) / absent (every other optimize check); tank rated under the flow reference (`384d6fb8`); two-tank wood modelled / not (`495d6b24`, both arms); DHW on (`43242c56` hot-water, `02bb0a69`, `b373b301`, `499eb4d6`, `979263b5`, `17730fd3`, `8d062eb9`, `ac159d7b`, `24899d07`) / off (the space-only optimize checks); PV surplus sensor present (`45535842`, `df43b236`, `cb686f74`) / absent (`_pv_surplus` None paths untouched, pinned before); manual pins space (`c87a208a`, `b5267853`, `69bbbda7`, `7add1271`, `de6d4fb9`, `92c9617c` .. `9384ba6e`, `32915bf0`, `37394cac`) / hot water (`5fc3725f`, `17730fd3`) / none (`9d25ee00`'s null arm); ECL110 displacement surface (`36d40b7b`, `40f9510e`); holiday calendar on / off (`dacd4cc6`, both arms); external total cap (`ac159d7b`, `24899d07`, capped and uncapped). Cooling, zones and emitters are reached by no site. Null control for unconfigured keys: the production diff is empty, so every install's behaviour and every golden are byte-identical by construction.

## Head

`339048fa29a2c33a65826df51d836faa684f71ff` merges the authored code head `8e61dd785004c12332079ae0cee28c6bd7e04dfb`.

`8e61dd785004c12332079ae0cee28c6bd7e04dfb`, one commit on `c40ee5246080bdfe15f8699e1ae0b8e0224da7bc`: it deletes `tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CMP_BOUND.f3bd0f4a.json`. The merge of main (`2d8400a7`, `8c2ab03d`) brought main's `killed_by` row for the same anchor (from `9f309485a3`, killed by main's `_pin_deb28126` in `tests/guard_pins.py`), so the site sat under both `killed_by` and `survivor_triage` and the required `tests / mutation` lane refused the ledger's canonical form. Re-measured at this head with the triage row removed: `python3 tests/mutation_table.py --anchor 'custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw CMP_BOUND f3bd0f4a' --scripts tests/guard_pins.py` prints `baseline tests/guard_pins.py: rc=0 failed=0`, `null control ... NULL_COMMENT survived tests/guard_pins.py`, `PIN RE-VERIFICATION: 1 reproduced` and `killed by tests/guard_pins.py: custom_components/heatpump_optimizer/optimizer.py:6024 CMP_BOUND`, so the `killed_by` row stands. No other ledger row this branch adds has a twin in the other directory (each added file's basename checked against both). `git merge-tree --write-tree origin/main HEAD` reports no conflict.

`2d8400a74c43a01af60357c358d08d81fb04a39c`, the merge of origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` into the build head `e4ede30b9ad129b56224e1b128b29f27b8fa4058` (merge base of the build `578ebe43c3ae3fdf1151e2404b1c6bec9457598f`). The merge resolves:
- `tests/guard_pins.py`: both sides appended a pin block at the same place; the resolution keeps both, this branch's `R11-MUTPIN-optimizer` block and main's `R11-MUTPIN-sysid` block, and `main()` runs both registries.
- `tests/mutation_ledger/killed_by/optimizer.py/`: 11 rows were added on both sides (`2641a2a6`, `22184b9a`, `86078a63`, `253672a0`, `ed2d6ba6`, `8d062eb9`, `24899d07`, `ac159d7b`, `de6d4fb9`, `5fc3725f`, `7add1271` anchors' rows) with the same anchor, `old` line and `killed_by` (`tests/guard_pins.py`); only the reason text differed, and main's recorded row is kept. `tests/mutation_survivors.json` merged clean and is byte-identical to main's.
- The `b467baf0` check stubbed `simulate_trajectory` with a 7-tuple; main's `simulate_trajectory` returns 8 values (`thermal_model.py`), so on the merged tree the stub raised in `_tighten_buffer_caps`' unpack and the check read FAIL. The stub now returns 8 values. Re-proved on the merged tree by hand: the check is `ok` unmutated and FAIL with `if refused is None:` mutated to `if False:` (the same GUARD_OFF mutant), the file restored after.

Main changed optimizer.py by 9 insertions and 6 deletions since the build's base; at the merged head every operator's `--list` reads 0 unpinned optimizer.py sites (Figures), so every anchor below still matches a ledger row. The per-mutant table below is the build head's run; on the merged head only `b467baf0` was re-driven.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec <spec> --timeout 600 --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`, the spec every one of the 93 inventory mutants (`old` widened to the nearest unique context where a line repeats) plus `L1838_CONST_51d622d2_semantic`, run at the head (proof commit `56c9b14ae9`, whose tree differs from the head only by the 85 ledger rows, which the driver does not read) and, the control, in a worktree of the merge base:

```
NULL                               head SURVIVED base SURVIVED
L797_GUARD_OFF_dacd4cc6            head KILLED   base SURVIVED
L1563_CMP_BOUND_7702a21b           head SURVIVED base SURVIVED
L1567_CLAMP_DROP_78426205          head KILLED   base SURVIVED
L1573_CMP_BOUND_5b2af4e0_1         head KILLED   base KILLED
L1573_CMP_BOUND_5b2af4e0_2         head KILLED   base SURVIVED
L1574_CMP_BOUND_5e969940           head SURVIVED base SURVIVED
L1838_CONST_51d622d2               head KILLED   base KILLED
L2161_CMP_BOUND_26cd5e23           head KILLED   base SURVIVED
L2243_CMP_BOUND_fc7a9935_1         head SURVIVED base SURVIVED
L2243_CMP_BOUND_fc7a9935_2         head SURVIVED base SURVIVED
L2243_CMP_BOUND_fc7a9935_3         head KILLED   base KILLED
L2247_CMP_BOUND_26c7dead           head SURVIVED base SURVIVED
L2403_GUARD_OFF_6db9f7d9           head SURVIVED base SURVIVED
L2411_CMP_BOUND_43242c56           head KILLED   base SURVIVED
L2416_CMP_BOUND_ac6d90d7           head KILLED   base SURVIVED
L2474_CMP_BOUND_43242c56           head KILLED   base SURVIVED
L2529_CLAMP_DROP_c87a208a          head KILLED   base SURVIVED
L2534_CMP_BOUND_b5267853           head KILLED   base SURVIVED
L2609_CLAMP_DROP_c87a208a          head KILLED   base SURVIVED
L2611_CMP_BOUND_69bbbda7           head KILLED   base SURVIVED
L2985_GUARD_OFF_43e0c376           head KILLED   base SURVIVED
L2987_GUARD_OFF_19e7fefe           head KILLED   base SURVIVED
L2987_CMP_BOUND_19e7fefe           head SURVIVED base SURVIVED
L3006_GUARD_OFF_54840de4           head KILLED   base SURVIVED
L3364_GUARD_OFF_ddd90b1f           head KILLED   base SURVIVED
L3364_CMP_BOUND_ddd90b1f           head KILLED   base SURVIVED
L3373_CLAMP_DROP_b145889a          head SURVIVED base SURVIVED
L3515_CLAMP_DROP_1a5e5be6          head KILLED   base SURVIVED
L3516_CLAMP_DROP_a8295e2d          head KILLED   base SURVIVED
L3525_CLAMP_DROP_9bb715a6          head KILLED   base SURVIVED
L3592_GUARD_OFF_055feb1c           head KILLED   base SURVIVED
L3592_CMP_BOUND_055feb1c           head KILLED   base SURVIVED
L3962_CMP_BOUND_a1e0230e           head SURVIVED base SURVIVED
L4260_GUARD_OFF_2295f470           head KILLED   base SURVIVED
L4262_CLAMP_DROP_490abb71_1        head KILLED   base SURVIVED
L4262_CLAMP_DROP_490abb71_2        head KILLED   base SURVIVED
L4398_GUARD_OFF_2641a2a6           head KILLED   base SURVIVED
L4416_CMP_BOUND_ed2d6ba6           head KILLED   base SURVIVED
L4421_CLAMP_DROP_85664bbe          head SURVIVED base SURVIVED
L4422_CLAMP_DROP_d283bb4f          head SURVIVED base SURVIVED
L4437_CLAMP_DROP_22184b9a_1        head KILLED   base SURVIVED
L4437_CLAMP_DROP_22184b9a_2        head KILLED   base SURVIVED
L4452_CMP_BOUND_253672a0           head KILLED   base SURVIVED
L4453_CLAMP_DROP_86078a63          head KILLED   base SURVIVED
L4700_GUARD_OFF_9d25ee00           head KILLED   base SURVIVED
L4710_GUARD_OFF_7add1271           head KILLED   base SURVIVED
L4714_GUARD_OFF_5fc3725f           head KILLED   base SURVIVED
L4742_CMP_BOUND_de6d4fb9           head KILLED   base SURVIVED
L4742_BOOLOP_de6d4fb9              head KILLED   base SURVIVED
L4792_CMP_BOUND_d9b2b8a5           head KILLED   base SURVIVED
L4878_CMP_BOUND_77fcf2f4           head SURVIVED base SURVIVED
L4899_CMP_BOUND_99240c85           head SURVIVED base SURVIVED
L4993_CMP_BOUND_934404a3           head SURVIVED base SURVIVED
L5041_CMP_BOUND_d7face80           head KILLED   base SURVIVED
L5063_BOOLOP_02bb0a69              head KILLED   base SURVIVED
L5068_CMP_BOUND_b373b301           head KILLED   base SURVIVED
L5069_CLAMP_DROP_499eb4d6          head KILLED   base SURVIVED
L5070_CMP_BOUND_979263b5           head KILLED   base SURVIVED
L5102_CLAMP_DROP_e843c472_1        head SURVIVED base SURVIVED
L5102_CLAMP_DROP_e843c472_2        head SURVIVED base SURVIVED
L5209_GUARD_OFF_cf033f9b           head KILLED   base SURVIVED
L5219_CMP_BOUND_d4fe0ab5           head KILLED   base SURVIVED
L5224_GUARD_OFF_720b1445           head SURVIVED base SURVIVED
L5285_GUARD_OFF_b467baf0           head KILLED   base SURVIVED
L5377_CMP_BOUND_92c9617c           head KILLED   base SURVIVED
L5378_CMP_BOUND_796b2800           head KILLED   base SURVIVED
L5387_CMP_BOUND_1a159a14           head KILLED   base SURVIVED
L5390_CMP_BOUND_60d71c27           head KILLED   base SURVIVED
L5393_CMP_BOUND_100f498e           head KILLED   base SURVIVED
L5394_CMP_BOUND_9384ba6e           head KILLED   base SURVIVED
L5413_CLAMP_DROP_17730fd3          head KILLED   base SURVIVED
L5436_CMP_BOUND_32915bf0_1         head KILLED   base KILLED
L5436_CMP_BOUND_32915bf0_2         head KILLED   base SURVIVED
L5449_CLAMP_DROP_65c77e76          head KILLED   base KILLED
L5457_CLAMP_DROP_37394cac          head KILLED   base SURVIVED
L5647_CLAMP_DROP_e50408a5          head KILLED   base SURVIVED
L5834_CMP_BOUND_45535842           head KILLED   base SURVIVED
L5840_CMP_BOUND_df43b236           head KILLED   base SURVIVED
L5842_CLAMP_DROP_cb686f74          head KILLED   base SURVIVED
L6021_CMP_BOUND_f3bd0f4a           head SURVIVED base SURVIVED
L6065_CLAMP_DROP_8d062eb9          head KILLED   base SURVIVED
L6076_CMP_BOUND_ac159d7b           head KILLED   base SURVIVED
L6082_CMP_BOUND_24899d07           head KILLED   base SURVIVED
L6158_GUARD_OFF_495d6b24           head KILLED   base SURVIVED
L6190_GUARD_OFF_384d6fb8           head KILLED   base SURVIVED
L6190_CMP_BOUND_384d6fb8           head SURVIVED base SURVIVED
L6213_GUARD_OFF_cf0ef9fc           head SURVIVED base SURVIVED
L6213_CMP_BOUND_cf0ef9fc           head SURVIVED base SURVIVED
L6616_CMP_BOUND_36d40b7b           head KILLED   base SURVIVED
L6617_CMP_BOUND_391508c8           head SURVIVED base SURVIVED
L6628_CLAMP_DROP_40f9510e          head KILLED   base SURVIVED
L6669_GUARD_OFF_3b62d281           head KILLED   base SURVIVED
L6678_CMP_BOUND_42c879d9           head SURVIVED base SURVIVED
L1838_CONST_51d622d2_semantic      head KILLED   base KILLED
```

`L6021_CMP_BOUND_f3bd0f4a` above is the build head's run, before main's `_pin_deb28126` was merged; at the current head the site is KILLED (`## Head`), and main's `killed_by` row holds it. Every `killed_by` row's anchor has all its mutants KILLED at the head. Of the 69 inventory mutants under those anchors, 65 SURVIVED the merge base's `tests/guard_pins.py`; the other 4 were already killed there by existing checks, each sharing its anchor with a twin that survived or with a box survivor record: `5b2af4e0`'s `x >= ub` twin (`f077d8a9`), `32915bf0`'s `j > 0` twin (`ce686724`, `8fd14c24`, `856aa341`, `fe3e41de`), the uncompilable CONST mutant (any importing driver) and the drained `65c77e76` (the box's own kill: rc=0 failed=0 -> rc=1 failed=1). The CONST site's meant value `4e-05` is killed at both ends by the existing `3067ff76`, so this PR adds no check for it. `fc7a9935`'s `dt < 0` twin is killed at both ends by the existing `01e740ed`; its anchor is triaged equivalent for the two twins that survive.

## Null control

The NULL mutant SURVIVED both runs. Unmutated head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 520 GUARD PIN CHECKS PASSED` at the build head (the merge base: 458; the 62 added checks each `ok`), and `ALL 568 GUARD PIN CHECKS PASSED` at the merged head `2d8400a7`, every `R11-MUTPIN-optimizer` check `ok`. Each equivalent anchor's mutants SURVIVED the head run, which is the reasons' measured half; the other half is the argument in each row.

## Figures

- optimizer.py unpinned sites, base 93 -> head 0: `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep -c 'UNPINNED custom_components/heatpump_optimizer/optimizer\.py:'; done`: base BOOLOP 2, CLAMP_DROP 24, CMP_BOUND 47, CONST 1, GUARD_OFF 19, RAISE_DEL 0, RETURN_DEL 0; head 0 on every operator, at the build head and again at the merged head `2d8400a7`. The base reading is the count's null control.
- Kill rate: 69 killed and pinned by this PR / 93 in scope; 1 killed by main's existing check (`f3bd0f4a`); equivalent 23 sites (20 anchors); gap 0. Rule: a site is a `--list` row; a site is killed when its spec mutant is KILLED in the head run above.
- Survivor register rows: `grep -c 'heatpump_optimizer/optimizer.py:' tests/mutation_survivors.json` reads 19 at base and build head, and 29 at the merged head, where the file is byte-identical to main's (the nightly writer's rows).
- Scope: `python3 tests/closure.py select --diff 578ebe43c3` at the build head prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out`, and `--diff $(git merge-base origin/main HEAD)` at the merged head prints the same mode line: `tests/guard_pins.py` (`ALL 520 GUARD PIN CHECKS PASSED` at the build head, `ALL 568` at the merged head), `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/entities.py` (`ALL 2898 ENTITY CHECKS PASSED`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at the merged head.
- `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)` at the merged head: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `tests / mutation` (job 147985238577, at `c40ee5246080bdfe15f8699e1ae0b8e0224da7bc`): `MUTATION TABLE REFUSED -- the ledger is not in canonical form: ... _optimize_with_dhw CMP_BOUND f3bd0f4a: recorded under both killed_by and survivor_triage`. Cause: this branch's `survivor_triage` row and main's `killed_by` row (`9f309485a3`) for the same anchor met in the merge of main (`2d8400a7`/`8c2ab03d`), each a separate file path, so git merged them without a conflict. Fixed at `8e61dd785004c12332079ae0cee28c6bd7e04dfb` (`## Head`): the site is killed by main's `_pin_deb28126`, so the triage row is deleted. Cheaper detector: one exists. The same refusal is `ledger_form_problems`, which `python3 tests/mutation_table.py --scope changed --max 0` reaches before any baseline: it printed this exact refusal at `c40ee52460` in 0.7 s. Neither `remerge_main.sh` after the merge nor prepr's `ci predict` step (which at this head reads `no closures, fast, governance or instrument red predicted`) runs it; standing cost of adding it to either: under 1 s per run, source-only.

## Forward-carry

none

## Friction

- mutation-table-const-literal: unenforced: the CONST operator's `_NUM` pattern (`-?\d+\.?\d*`) doubles only the leading digits of a literal, so an exponent, hex or binary literal yields a mutant that does not compile: 3 of the tree's 310 CONST inventory mutants (rule: `compile()` each `--list CONST` mutant's line; `fault_log.py` 0xFFFFFFFF, `modbus_prefill.py` 0b1111111, this module's `2e-5`), and the box reported this module's alive against every driver, a red that is no kill. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


