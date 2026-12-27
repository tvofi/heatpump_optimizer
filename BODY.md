Part 2 of R12-ONE-ENGINE (design `819eae91ebd7e64665214dadadceda30e9bc6f6d`, approved `5de7b8d89d49da771b764a6370c4e42178a6bde1`, section 4 part 2): zone groups step exactly for heat and weather held over the step, removing `s_inv`, `alpha`, `beta`, and `k_slab_eff`. One- and two-zone plans do not move (57/57 equal to the bit); plans of stored zone groups move.

Stacked on approved `R12-ONE-ENGINE-P1` (`1ddb1da33f2b6f308417bd1cb553607bc7cea85b`, verdict `e14e7f19e30c`) with approved repaired `R12-SIMPLIFY-P08` (`f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`, verdict `9dbecb3c15edb`) merged cleanly into `a984e5ce4effd05fec4078671b4a48d9cd87784c` (without checking out `c95382882169`). `tests/structure_budgets.json` auto-merged via `LEDGER-MERGE` (`class_excess_loc=15514`, `module_excess_loc=19946`).

Exact P2 diff (`5` files against the P08+P1 merged base tree `933ff01ded355be641f4475163acce85bc302eac`):
- `custom_components/heatpump_optimizer/zone_physics.py`
- `dev/audit/harnesses/r12_exact_zone_step.py`
- `tests/closures.json`
- `tests/features_surface.py`
- deleted `tests/mutation_ledger/killed_by/zone_physics.py/step_air_slab.RETURN_DEL.4ce48fa8.json`

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched. Comments and docstrings in `zone_physics.py` touched by the diff are updated in place. No new special-case gate, threshold, or branch is added: only `0.0` clipping for floating-point rounding under `phi` and `gain`, `np.finfo(np.float64).tiny` under `decay` for the zero-loss rate limit, and `@lru_cache(maxsize=4)` keyed on immutable `(zones, u_eff.tobytes(), dt_hours)`.

**Merge condition for the orchestrator.** Design review note 2 gates part 2 on `R12-ONE-ENGINE-CPU` if 32 groups exceed 30 s. On merged P08+P1 (where `_with_continuation` retains original starts alongside moved starts), 16 and 32 groups exceed 30 s on both the old and new steps (timing table below; 32 groups behind a valve already exceeded 30 s pre-P08). With the matrices cached, the two `einsum` sums per step over the house's nodes are the largest added cost at many groups (for `R12-ONE-ENGINE-CPU`).

## D12 combination matrix (merged P08+P1 base)

One number per house: the product objective in a 30 s plant moving by the old step, settled for five days, with `zone_groups` confirmed read by `ThermalParameters.from_config`. Pairs come from `dev/audit/harnesses/r12_exact_zone_step.py run` across all 25 covering installs of `tests/plant_cells.py` (61 paired variants total: 18 rows with 3 variants, 7 rows with 1 variant): **12 better, 13 equal, 0 worse**.

`sum number: old 6959.394 new 6957.539`; `sum bill: old 1429.271 new 1424.956`; `sum cold_kh: old 0.616 new 0.631`; `sum hot_kh: old 0.000 new 0.000`; `solve time new / old, median 1.09; longest new solve 207.1 s`.

| row | setup | groups | valve | variants | number old | new - old | spread old / new | plan off by, K old / new | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0 | d12-installs F | 4 | manual | 1 | 71.553 | -0.2901 | 0.0000 / 0.0000 | 0.146 / 0.125 | better |
| 1 | two tank + every part at 3000 L | 1 | manual | 3 | 93.898 | -0.0001 | 0.0008 / 0.0012 | 0.083 / 0.088 | equal |
| 2 | no_valve/zones=True/wood=True/dhw=combi custom/buffer=probe only/valve=True | 2 | manual | 1 | 64.135 | -0.1489 | 0.0000 / 0.0000 | 0.012 / 0.001 | better |
| 3 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=small/valve=True | 3 | manual | 3 | 91.791 | +0.0476 | 0.0988 / 0.1125 | 0.015 / 0.015 | equal |
| 4 | minimal + tanks 120/120/60 L | 4 | none | 3 | 77.690 | -0.1445 | 0.0920 / 0.1032 | 0.022 / 0.001 | better |
| 5 | minimal + tanks 750/750/300 L | 1 | none | 3 | 84.600 | +0.0525 | 0.1106 / 0.2174 | 0.001 / 0.000 | equal |
| 6 | two tank + joined tanks, supply probe | 2 | manual | 3 | 111.153 | +0.1789 | 0.2216 / 0.3859 | 0.008 / 0.006 | equal |
| 7 | single_tank_valve/zones=True/wood=True/dhw=combi external_station/buffer=large/valve=True | 3 | manual | 3 | 224.521 | -0.0053 | 0.6189 / 0.1145 | 0.138 / 0.138 | equal |
| 8 | minimal + tanks separate, inlet buffer_bottom | 4 | none | 3 | 142.388 | -0.6715 | 0.1067 / 0.0810 | 0.016 / 0.001 | better |
| 9 | minimal + emitters radiators/radiators | 1 | none | 3 | 102.570 | +0.1826 | 0.2090 / 0.3837 | 0.026 / 0.001 | equal |
| 10 | minimal + pump outlet 55 C | 2 | manual | 3 | 35.303 | +0.0024 | 0.0684 / 0.0745 | 0.040 / 0.041 | equal |
| 11 | minimal + emitters floor/floor | 3 | none | 3 | 85.438 | -0.0014 | 0.1160 / 0.0386 | 0.006 / 0.000 | equal |
| 12 | minimal + room heat | 4 | none | 3 | 1545.496 | -0.0284 | 0.0416 / 0.0115 | 0.004 / 0.000 | equal |
| 13 | d12-installs E + set-point | 1 | none | 3 | 66.857 | -0.0104 | 0.0084 / 0.0067 | 0.001 / 0.000 | better |
| 14 | two_tank_4way/zones=False/wood=True/dhw=combi internal_coil/buffer=probe only/valve=True | 2 | manual | 1 | 251.230 | -0.0324 | 0.0000 / 0.0000 | 0.004 / 0.004 | better |
| 15 | d12-installs E + heat-curve entity | 3 | none | 3 | 3073.576 | -0.1172 | 0.0321 / 0.0073 | 0.029 / 0.001 | better |
| 16 | two tank + cop sensor | 4 | manual | 1 | 57.358 | -0.0275 | 0.0000 / 0.0000 | 0.007 / 0.009 | better |
| 17 | two tank + valve smart_read | 1 | smart_read | 3 | 85.996 | +0.0011 | 0.0071 / 0.0044 | 0.079 / 0.082 | equal |
| 18 | two tank + meter sees dhw | 2 | manual | 3 | 99.826 | -0.0486 | 0.0868 / 0.0896 | 0.019 / 0.017 | equal |
| 19 | minimal + masonry heater, lower zone | 3 | none | 3 | 147.300 | -0.1236 | 0.0090 / 0.0090 | 0.005 / 0.000 | better |
| 20 | two tank + wood coil, 100 L wood tank | 4 | manual | 3 | 136.898 | +0.0114 | 0.0643 / 0.0422 | 0.034 / 0.034 | equal |
| 21 | d12-installs E + frequency entity | 1 | none | 3 | 69.105 | +0.0089 | 0.0215 / 0.0766 | 0.001 / 0.000 | equal |
| 22 | two tank + rooms | 2 | manual | 1 | 110.458 | -0.2252 | 0.0000 / 0.0000 | 0.035 / 0.015 | better |
| 23 | two tank + valve smart_write | 3 | smart_write | 1 | 89.830 | -0.0367 | 0.0000 / 0.0000 | 0.032 / 0.030 | better |
| 24 | minimal + dhw jacket | 4 | none | 1 | 40.425 | -0.4296 | 0.0000 / 0.0000 | 0.008 / 0.000 | better |

Every row with a positive single-draw delta was expanded to 3 variants (`3, 6, 7, 10, 17, 18, 20`); all 7 resolved to `equal` inside paired null spread. Unread option keys are entities and two-floor fields replaced by `zone_groups` (none affect the step itself).

## Bounded followed-day slice (merged P08+P1 base)

4-group `FOLLOWED` setups at the form's longest replan cadence (`steps=8`, 120 min), single draw (`draw=0`), `0` unread keys:

| row | setup | valve | number old | new - old | spread old / new | cold / hot K.h | verdict |
|---|---|---|---|---|---|---|---|
| 1008 | no valve, followed, planned every 120 min, losing 1.0 times the plan | none | 87.358 | -0.4189 | 0.0000 / 0.0000 | 0.000 / 0.000 | better |
| 1018 | valve, followed, planned every 120 min, losing 1.0 times the plan | smart_write | 104.031 | -0.0330 | 0.0000 / 0.0000 | 0.000 / 0.000 | better |
| 1028 | direct slab, followed, planned every 120 min, losing 1.0 times the plan | manual | 104.197 | -0.1595 | 0.0000 / 0.0000 | 0.000 / 0.000 | better |
| 1118 | valve, followed, planned every 120 min, losing 1.1 times the plan | smart_write | 203.293 | +8.6082 | 0.0000 / 0.0000 | 0.000 / 0.000 | worse (single draw, unlearned mismatch) |

`sum bill` (rows 1008, 1018, 1028): old `170.120`, new `170.456`; `sum number`: old `295.587`, new `294.975`. At `loss=1.0` (matched plant), all 3 setups are better; at `loss=1.1` without the product's loss learner, row 1118 reads `+8.6082` on a single draw (consistent with r1's unlearned lossy-plant finding, where `refine` showed backward-Euler error kept rooms slightly warmer when the plant lost more than planned).

**Follow-up shard commands** (for multi-seed draws, 30 min cadence `steps=2`, and the coordinator's live loss learner `live`, run externally to avoid seat timeouts; note `r12_exact_zone_step.py read` requires both `old` and `new` keys present on each joined row dict):

```sh
# Extra single-day variants (rows 0, 2, 14, 16, 22, 23, 24 to 5 variants; others from 3..4)
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py run OUT.jsonl PART/OF all 5
# Multi-seed follow at 30 min (steps=2) and 120 min (steps=8), loss=1.0 and 1.1
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py follow OUT.jsonl "no valve" 2 0-5 1.0
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py follow OUT.jsonl "valve" 2 0-5 1.0
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py follow OUT.jsonl "direct slab" 2 0-5 1.0
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py follow OUT.jsonl "valve" 2 0-5 1.1
# Coordinator live runs (12-day learner settle, 30 min and 120 min, matched and lossy plants; repeat with :11..:18 and cadence 8)
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py live OUT.jsonl "no valve" 2 0-1 1.0 old,new
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py live OUT.jsonl "valve" 2 0-1 1.0 old,new
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py live OUT.jsonl "direct slab" 2 0-1 1.0 old,new
PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_exact_zone_step.py live OUT.jsonl "valve" 2 0-1 1.1 old,new
```

## Solve timing (CPU s, merged P08+P1 base)

| Groups | No valve, old / new (ratio) | Valve 300 L, old / new (ratio) |
|---|---|---|
| 4 (best of 2) | 16.8 / 18.1 (1.08) | 25.6 / 25.3 (0.99) |
| 16 (best of 2) | 48.0 / 75.3 (1.57) | 51.5 / 63.2 (1.23) |
| 32 (1 run) | 55.8 / 78.5 (1.41) | 91.0 / 144.7 (1.59) |

## Head

c1b23d70c2e056d54659f9024a1732db96e6c177

## Mutation proof

Tested in an isolated `git archive HEAD` copy against the 10 fast P2 checks from `tests/features_surface.py` (32-room exactness checks in `R12-NZONE-PHYSICS` plus `R12-ONE-ENGINE-P2`; baseline `25.30s rc=0`, inert comment control `26.04s rc=0`): **15 killed, 1 equivalent survivor**:

- `KILLED` `zone_physics.py:86 RETURN_DEL` (`build_step_operators`): `AttributeError: 'NoneType' object has no attribute 'slabs'`
- `KILLED` `zone_physics.py:101 CLAMP_DROP` (`decay` tiny floor): `FloatingPointError: invalid value encountered in divide`
- `KILLED` `zone_physics.py:104 CLAMP_DROP` (`phi >= 0`): `FAIL 32 rooms in a row ... [-4.205412585474711e-16 0.0]`
- `KILLED` `zone_physics.py:105 CLAMP_DROP` (`gain >= 0`): `FAIL 32 rooms in a row ... [0.0 -1.9785650451514234e-17]`
- `KILLED` `zone_physics.py:129 RETURN_DEL` (`step_air_slab`): `TypeError: cannot unpack non-iterable NoneType object`
- `KILLED` `zone_physics.py:104 LINE_REVERT` (revert `phi` to `s_inv`): `NameError: name 'matrix' is not defined`
- `KILLED` `zone_physics.py:106 LINE_REVERT` (revert `u_eff, slabs` to `is_slab, dt_hours`): `TypeError: StepOperators.__init__() got an unexpected keyword argument 'is_slab'`
- `KILLED` `zone_physics.py:96 CONST_SWAP` (`conductance.sum(axis=2)`), `:102 CONST_SWAP` (`swapaxes(mode, 2, 2)`), `:121 CONST_SWAP` (`air.shape[2]`), `:123 CONST_SWAP` (`to_air[:, ops.slabs] = 1.0`), `:124 CONST_SWAP` (`axis=2`), `:125 CONST_SWAP` (`axis=2`), `:104 CONST_SWAP` (`max ..., 1.0`), `:105 CONST_SWAP` (`max ..., 1.0`)
- `SURVIVED` (equivalent) `zone_physics.py:91 CONST_SWAP` (`reshape(-2, ...)` behaves identically to `reshape(-1, ...)` in numpy)

Note: `tools/audit/seat/mutant_run.py --probe` returned `VACUOUS` when passed the untracked scratch slice runner because `mutant_run.py` requires a tracked test file; full `tests/features_surface.py` took ~306 s on the shared 4-core box and passed `1327/1327`.

### Unpinned sites (`zone_physics.py`)

8 total drawable unpinned sites (5 P2-added, 3 untouched in `WalkTrail.taken_up`):
- `custom_components/heatpump_optimizer/zone_physics.py:build_step_operators RETURN_DEL 1c178325`: pinned by mutation-autofix (killed above)
- `custom_components/heatpump_optimizer/zone_physics.py:_operators CLAMP_DROP 1df7278c`: pinned by mutation-autofix (killed above)
- `custom_components/heatpump_optimizer/zone_physics.py:_operators CLAMP_DROP 6f2e49cb`: pinned by mutation-autofix (killed above)
- `custom_components/heatpump_optimizer/zone_physics.py:_operators CLAMP_DROP b3c132a4`: pinned by mutation-autofix (killed above)
- `custom_components/heatpump_optimizer/zone_physics.py:step_air_slab RETURN_DEL bdd7485c`: pinned by mutation-autofix (killed above)

## Null control

- Bit-equal 1- and 2-zone capture comparison against the exact P08+P1 merged base (`1c402482fb818b3075648c8109350694652dca26`, tree `933ff01ded355be641f4475163acce85bc302eac`): **57/57 EQUAL, 0 diffs** (50 golden scenarios, 6 `coord_*`, `config_flow`). Zero scenarios in `tests/golden.py` configure `zone_groups`, so 1- and 2-zone installs never enter `build_step_operators` or `step_air_slab`. First 39 scenarios verified by Python equality and final 18 by strict canonical `json.dumps(..., indent=1, sort_keys=True)` equality.
- On P1's backward-Euler step, `tests/features_surface.py`'s `R12-ONE-ENGINE-P2` checks fail (as recorded in r1: 0.17 K difference between one hour and two halves, 11.75 vs 10.07 C for a room alone).

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`, 156.3 s, zero budget raises; `module_excess_loc 19946 <= 19946`, `class_excess_loc=15514`).
- `python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=24 void=1 failed=0` (`rc=0`, 183.6 s).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 1c402482fb818b3075648c8109350694652dca26`: `claims hygiene: 1c402482fb818b3075648c8109350694652dca26 ok` (`rc=0`).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 1327 FEATURE CHECKS (surface) PASSED` (`rc=0`).
- `tools/audit/archscore/score.py` (14/15 jobs/tripwires via `vector.measure(..., only=...)`, excluding `hub_solve_writes`): `Architecture score: dS +0.0000 NULL` (base 290.7 s, head 292.5 s).
- `tests/env_drift.py --capture` (all 57 scenarios, P08+P1 merged base vs `c1b23d70c2`): `57/57 EQUAL, 0 diffs`.
- `dev/audit/harnesses/r12_exact_zone_step.py run` (all 25 covering rows, 61 paired variants): `12 better, 13 equal, 0 worse`; `sum number: 6959.394 -> 6957.539`; `sum bill: 1429.271 -> 1424.956`; median solve ratio `1.09`.
- `dev/audit/harnesses/r12_exact_zone_step.py follow` (4 rows, `steps=8`, `draw=0`): `3 better` at `loss=1.0` (`sum number: 295.587 -> 294.975`), `1 worse` at `loss=1.1` (`203.293 -> 211.901`, single draw, unlearned mismatch).
- `dev/audit/harnesses/r12_exact_zone_step.py time` (4, 16, 32 groups, CPU s): table above.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-one-engine-p2 --commits 1c402482fb818b3075648c8109350694652dca26..HEAD --over 1c402482fb818b3075648c8109350694652dca26`: `rc=0`.

## Red checks

- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base 1c402482fb818b3075648c8109350694652dca26 --max 0`: `rc=1` due to 30 pre-existing stale `killed_by` records in `dhw_planner.py`, `fd_gradient.py`, `optimizer.py`, `pump_schedule.py`, and `valve_store.py` (identical with `--base f6ffcce2a12c` and `--base 1ddb1da33f2b`; `zone_physics.py` has 0 stale entries). Cheaper detector: none in P2's scope; pre-existing records belong to `ci-autofix` / base branch cleanup.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: full script hit `timeout 520` (`rc=124`) at `R11-SEAM-solver-coopt` with `0 FAIL` under shared VM load; `Zone groups` tail (`R12-NZONE-SOLVER`) ran `55` checks with `0 FAIL` before a cross-section variable (`_mt_coord`).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: full script hit `timeout 520` (`rc=124`) at `R12-SEAM-modes-F` (`675` lines, `0 FAIL`); tail `#4457..11695` ran `1065` lines with `0 FAIL` before `_r12p5_decl`; `R12-NZONE-LEARNER` ran `17` checks with `0 FAIL` before `_ZL_ROOM`.
- `python3 tools/audit/archscore/score.py --diff 1c402482fb HEAD`: timed out at 600 s inside `hub_solve_writes` (unchanged from r1); all other 14 jobs/tripwires ran via `vector.measure(..., only=...)` giving `dS +0.0000 NULL`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
  Third-party: none
