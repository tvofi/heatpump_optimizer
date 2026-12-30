3 product, 12 test

Head 820242c65bb0f6e8631a0d9b985768e3d2442776, base 897ad68493c99734f24491af63b52992f74ad281. With product.diff and tests.diff: features_surface.py 1474 of 1474, optimality.py 116 of 116.
The gate's surface log stopped at a crash. Behind it were two more red checks and one product fault that no check read.

## Product, worst first

1. **A house of zone groups without a valve reports a wrong slab temperature when it is stepped.** `zone_physics.py:_pack_unvalved_state` weighs the slabs by floor area; the batch and the valved step weigh them by mass. Two slabs of 8 and 1 kWh/K, 6 h: 32.0 C stepped, 24.0 C run whole; 24.0 C both ways on the base. The zones' own temperatures are right; the house's one slab figure is not. No check was red for it.
   Repair: the step ends in `with_zone_temperatures`, as the valved step does; the second packer goes. New check: "a house stepped is the same house run whole to the last bit, ...".
2. **Negative free heat cools the tank in a single step** (red: "a step's measured heat stands for the pump's ... a second source never cools a tank"). `_horizon` clamps it at 0; `thermal_model.py:simulate_step` builds its `StepInput` past that clamp. At -2 kW for 15 min the tank ends 0.57 K colder; on the base 0. The measured-heat half of the check is right. Not shown: that production can pass a negative figure.
   Repair: the same clamp where the `StepInput` is built.
3. **A stepped schedule is not its batch row to the bit** (red: "each of the 192 setups"). 64 of 192 setups differ, by at most 5.7e-14 K, so no plan is worse for it. The single step has its own arithmetic: the builtin `sum` compensates (Python 3.12+), the coefficients are multiplied by a reciprocal where the batch divides, and a 1x1/2x2 formula stands beside the general one. Ordinary houses without a valve differ too (3.6e-15 K one slab, 1.4e-14 K two floors).
   Repair: the step uses `step_nodes`, `einsum` and the batch's division; the small formula and its cache go. 0 of 192 differ.
   Cost, for the speed seat, noisy because the box was loaded: two floors about 34 to 56 us a step, one slab about 18 to 23.

product.diff also turns two reds of features_model.py green ("no valve, radiators above and radiators below: the state sysid starts from stands still"; "no valve, radiators and radiators: the reference thermostat holds ...") and adds none there.

## Test: optimality.py, 3 rows

| cell | gap base | gap head | verdict |
|---|---|---|---|
| dhw two winter_extreme | 0.37 %, claimed | 0.94 % | the claim is on the base (4364604517), not on the head |
| dhw two winter_moderate | 1.00 %, claimed | 0.66 % | the same commit |
| dhw one winter_narrow | 0.24 %, claimed | 0.00 % | the claim reads as closed; removed |

tests.diff restores the base's two entries word for word and removes the third. No new cell gets a claim. No closed loop was run: both gaps existed under the same name.

**Each plan priced by both engines**, head's plan less the base's, kr:

| cell | objective, old engine | objective, new engine | paid | coldest zone, new engine | K.h under target, new engine |
|---|---|---|---|---|---|
| extreme | +0.67 | +0.47 | -4.31 | 17.00 against 17.02 C | 33.9 against 33.3 |
| moderate | +0.60 | -0.11 | +2.35 | 16.96 against 17.01 C | 39.1 against 42.6 |
| narrow | +0.15 | +0.05 | +0.09 | 19.90 C, equal | 11.3, equal |

On extreme the lower payment is 3.3 kWh less bought; the house ends 0.5 K colder.

**Is the head systematically worse? Not measurably.** The null: 12 starts per tree, room moved by at most 0.02 K and tank by at most 0.1 K. That alone moves the shipped objective by sd 0.4 to 0.7 kr on the two red two-zone cells, on both trees. Head's plan less the base's, kr of objective, mean +- standard error of the 12:

| cell | new engine | old engine | starts with a gap over 0.1 %: base, head |
|---|---|---|---|
| extreme | -0.32 +- 0.20 | +0.03 +- 0.19 | 8, 6 of 12 |
| moderate | +0.37 +- 0.27 | +0.79 +- 0.29 | 7, 9 of 12 |
| two winter_typical (not red) | -0.17 +- 0.09 | -0.03 +- 0.09 | 5, 1 of 12 |
| narrow | -0.01 +- 0.01 | +0.10 +- 0.01 | 4, 6 of 12 |

Each solver is at a disadvantage in the engine it did not plan with. Moderate is the one cell where a real loss of some tenths of a krona is not excluded.

**A better plan is reachable that neither ships.** Extreme: 130.57 kr against 131.81 (head), 130.87 against 131.36 (base). Moderate: 106.22 against 106.93 (head), 106.02 against 107.09 (base). The start set misses it: none of its 7 starts reaches that basin. Price-ranked starts at 1.25 to 2 times the baseline's energy do, and so does the one at 0.75 of the headroom, which #4713 refused as a production start on money. On moderate the stop rule leaves 0.36 % as well (base 0.42 %).

**The narrow claim closed by luck.** In the new engine the base ladder's plan costs 18.96 kr against the head's 19.05, so a gap of 0.47 % is still there; the head's own ladder does not find it. The row can flip again with any change to the last digits. The certificate judges one start per cell; judging several would settle that.

## Test: features_surface.py, 9 checks

| check | why it is the test |
|---|---|
| a group whose emitter takes no share | `_unvalved_flows` now takes shares and masses in place of the zones; production passes all ten arguments |
| without a valve a metered step's heat arrives whole | the same call; both hold once called right |
| a house's plant weighs its zones | wanted 3.0 for a single group. The base's rule gives 7.0, and features_model.py ("a house of one group is sized as the one zone it is") pins that rule and is green on the head. Base's row restored |
| P1-a, every cell's plant is complete | wanted a diverter in combi houses. The pump heats a combi store's own water; the base draws none, nor does the head since 01c4a99ce8 |
| (g) the exchanger answer | wanted a coil or jacket accepted on a layered store, which has neither. Now refused there, and accepted when the same house answers "separate" |
| an unrecognised stored exchanger | the same: a combi store draws none |
| four groups on two joined tanks (the crash) | `_wood_share_vec` is now `wood_share` |
| two floors run as two groups (hidden by the crash) | 3.6e-15 K: `share x power / dT` against `total x share`, and features_model.py pins the second to the bit. Still exactly 0.0, now on a 1 kW/K house where both give one float |
| cached nzone_flow_set (hidden by the crash) | `_flow_balance` now takes one conductance per zone |

The approved design has no line on the diverter or the exchanger. Those three verdicts rest on the base's behaviour and on the design's "the pump heats the store's own water".

**Open, on the base too, not repaired:** a house with one zone group is simulated with the group's mass, but its experiment is sized with the room's. With 3 (group) and 7 kWh/K (room) stored, changing the 7 does not move the simulated air.

## Mutants

12 mutants, each run with the whole of features_surface.py, each red in its check (logs/mutants.txt). Product 1: `slabweight` (the new check, 4.56 K). Product 2: `clamp`. Product 3: `stepsum`. The test rows: `noshare`, `metered`, `onegroup`, `diverter`, `refuse`, `refuseall`, `ulp`, `uakey`, `writeable`. For the two restored claims the head itself is the mutant: without them both rows are red.
All ran before one line in `_step_unvalved_prep` was moved, and all but `onegroup` and `ulp` before two edits, in emitters.py and sysid.py, were taken back. The `wood_share` row has no mutant: the check calls the production function on both sides, so it cannot see a fault inside it.

## Commands

PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=897ad68493c99734f24491af63b52992f74ad281, one BLAS thread. "Repaired" is the head with both diffs.

| command | tree | rc | last line, or what was red |
|---|---|---|---|
| python3 tests/optimality.py | base | 0 | ALL 116 OPTIMALITY CHECKS PASSED |
| python3 tests/optimality.py | head | 1 | 3 of 116 OPTIMALITY CHECKS FAILED |
| python3 tests/optimality.py | repaired | 0 | ALL 116 OPTIMALITY CHECKS PASSED |
| python3 tests/features_surface.py | base | 0 | ALL 1460 FEATURE CHECKS (surface) PASSED |
| python3 tests/features_surface.py | head | 1 | AttributeError: ... no attribute '_wood_share_vec' |
| python3 tests/features_surface.py | repaired | 0 | ALL 1474 FEATURE CHECKS (surface) PASSED |
| python3 tests/features_model.py | head, repaired | 1, 1 | repaired: the head's reds by name, less the two above |
| python3 tests/guard_pins.py | head, repaired | 1, 1 | 2 of 937 GUARD PIN CHECKS FAILED, the same two |
| python3 tests/physics_metamorphic.py | head, repaired | 1, 1 | 1 of 38 PHYSICS METAMORPHIC ORACLES FAILED, the same one |
| python3 tests/features_dhw.py | head, repaired | 1, 1 | NameError: name '_r12c__r12c_tm' is not defined |
| python3 tests/structure.py | head, repaired | 1, 1 | red on both only for `recorded_at` |
| harness/cross.py plan, then score | base, head | 0 | logs/plan.log, logs/score.log; the 12 starts in logs/jit-plan.log, logs/jit-score.log |

**Not run:** closed loops; a check of the mutation ledger's rows for the removed functions; every other gate script.
