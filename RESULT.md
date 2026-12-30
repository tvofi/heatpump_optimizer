INCOMPLETE (4 product, 17 test; the last whole run with both diffs is under way)

Head 820242c65bb0f6e8631a0d9b985768e3d2442776, base a5b4956115a9a399e00bf0a157b2f22779569653, `tests/features.py`. Base: all 6440 checks pass. Head, carried past its crashes: 19 of 6416 checks fail and 22 statements crash. With both diffs: under way

`product.diff` and `tests.diff` each apply to the head with `git apply`; they belong together.

# Product

**1. The buffer tank beside a house without a valve no longer cools.** `zone_physics.py:274` (`stood = buffer`, under a docstring that says the tank "only stands and cools"); the scalar step leaves it alone too (`_step_unvalved_1z` 875, `_pack_unvalved_state` 833).
- Own number: a default two-zone house, tank at 40 C, one day: base falls 6.33 K, head 0.00 K. Repaired: 6.33 K.
- Who: every two-zone house without a valve (13 of the 70 D12 houses the one-engine design drew). The published tank temperature stands still. No room moves; some of these plans change with the repair, since the end tank is in the score. One-zone houses without a valve (19 of the 70) stood still on the base too; the design (part 3, last paragraph) lets them cool, and so does the repair.
- `tests/features.py` did not see this. `tests/physics_metamorphic.py` and `tests/features_model.py` do. The repair cures the one failing oracle of the first (0 of 38 fail) and 5 checks of the second.

**2. `REFERENCE_BASIS` stays 6 although the booked reference moved.** `ledger.py:92`. Its comment says to bump it when the booked reference changes; the exact step changes it on all six pinned installs.
- Own number: at most 0.0037 kWh of 87 a day (0.004 to 0.009 %).
- Who: every install. The bump means that the month under way at the update states no saving. The change is so small that keeping 6 would mislead nobody. **decision: owner** if that month matters more than the rule; the repair follows the rule as written. Without the bump, leave out the ledger hunk and the matching test hunks.

**3. The sub-step count is too low for a very light, strongly heated zone.** `zone_physics.py:143` `_worst_substep_rate`. It leaves out what the heated node loses to its neighbours "since their step is exact". The draw is still explicit, so a warmer room can end the step colder.
- Own number: one sub-step of the length the count allows has a matrix entry of -0.053 (count 7) and -0.153 (count 2) on the two failing houses. With the node's own conductance in the bound the counts are 8 and 3, with no negative entry.
- Who: 0 of 400 ordinary random houses, 3 of 400 extreme ones (emitter spread under 5 K, zone under 2 kWh/K). No ordinary house's count changes; 5 extreme ones get one sub-step more. No divergence: the spectral radius stays under 1.

**4. A model whose parameters are changed in place keeps walking the old house.** `zone_physics.py:766` `_prepared_plant` compares `cached.params == p`, the same object with itself. The base had no such memory.
- Own number: loss scale 1 to 1.5 in place: the step's answer is off by the whole change (0.05 K in 15 minutes); two zones to one: `ValueError`, one of the crashes.
- Who: no live house. The one production writer publishes a new object (0 stale in 44 such changes). But the tests write in place in about 200 places in this file alone, and a check that does so after a first step tests the wrong house.
- The repair keeps a copy to compare with. Cost: 2.4 us on a 6.7 us step without a valve, 4.6 on 9.6 with two zones; nothing measurable behind a valve. The seat on the one-zone batch step should know.

# Test

The new engine solves the air and slabs exactly over a step. Six checks charge a loss at the temperature the step starts from, which was right for the explicit step only. The design says this of its own balance check (section 7).

| Check | Verdict | Number that shows it | Mutant that turns the new check red |
|---|---|---|---|
| the emitters got what the valve outlet says | TEST | slab's loss over the step: 3.806360358 kW, gap 2e-13 (base, measured so: 1.1e-2) | emitters get 99.9 %: 3.8064 against 3.8026 |
| ceiling-saturating burn, identity closed | TEST | over the step at 7.5 min: 3e-14 kWh. At 15 min the 200 L wood tank takes two sub-steps, and the second one's tank loss, 1.252e-3 kWh, is what the check missed. One 15 min step equals two of 7.5 to the bit | same: 4.2e-4 kWh; 2 % more house loss: 9.8e-3 |
| a tank the burn cannot saturate | TEST | 1.7e-13 kWh | same |
| rate divides by the capacity the tank has | TEST | 1.3e-13 kWh | same: 9.4e-6 |
| unchanged above the guard | TEST | 7e-14 kWh | same |
| the wood tank's own capacity | TEST | 5e-14 kWh | same |
| D2-s2-01 hold at the settlement cap | TEST | the drift halves with the step (-2.80, -1.40, -0.70, -0.35 e-4 K/h at 60 to 7.5 s): the slab cools and the air follows; the cap itself is right. Now taken at step length 0, the bound kept at 1e-6 | 2 % more house loss: up to 1.3e-2 K/h |
| a flat fee moves no energy into either half | TEST | the null is one draw. Prices moved by a millionth move the day's energy 42.7 to 48.3 kWh at the head at equal score (0.15 %), and 42.7 to 45.0 on the base. Held to five such draws, slack still 0.5 kWh | the fee booked on the night alone: day 53.45 |
| #779, 1 of 64 cells | TEST | the base with its plant at 60 s steps gives the same 2 cells | 2 % more house loss in the plant: 1 cell |
| combi store without potable water gets no card | TEST | the check sets `one_store`, no config key; with `combi_store: layered` the cycle is off | cycle ignores the store: red |
| combi setup's edges (absent on the base) | TEST | the store feeds the hot water, as on the base; 01c4a99ce8 restored that edge on purpose, the check is older. The approved design drew it from the pump: a matter for the picture (part 2) | edge from the pump: red |
| direct slab uses the zone curve | TEST | curve equal to 1 ulp. Upper floor after a day 30.365 against 30.395; at 7.5 s steps both trees give 30.337 | 2 % more house loss: 30.08 |
| two-zone replay | TEST | the floors now pass heat within the step, so the lower one moves too, under a tenth of the upper | measured heat dropped: equal floors |
| set-point written between stop and restart | TEST | the stub sets `dhw_everyday_max_c`, removed; the arbiter reads `dhw_tank_setpoint` | last write hidden: (1, 0, 0, 0, [495.0]) |
| target 30 typed on a combi entry | TEST | hot water 4.5449 kWh at 0, 23 and 30, also 15.5337 at share 0.7; heating moves. The valve draws from the lower zone (combi design, section 1) | set-point follows the target: 5.18 |
| min-run decisions (after a crash) | TEST | stub with the removed `exo_kw` | ceiling read one step off: 6 seeds move |
| priced plan at no higher cost (hidden by a crash) | TEST | one draw of a local search: 0.07 % worse at the head here. Over 16 weathers 3 are worse on the base (up to 0.9 %), 1 at the head (1.7 %). Now summed over two installs and three weathers | one descent iteration: all worse |

The digests of the booked reference are re-recorded with finding 2, and the pins of month stamps go to 7.

**No tolerance was loosened but one**: the direct slab's five recorded walk values were compared to the bit and now to 1e-9 K. They pass through an eigenvalue solve whose last bits follow the BLAS build: 96 steps of about 1e-15 of 60 C are under 1e-11 K.

**The crashes**, four causes:
1. Three stubs carry `exo_kw`: TEST.
2. Eight calls of the objective pass the removed hot-water flux as `None`, so the vector landed in `descent`: TEST.
3. One zone for two in place: finding 4.
4. Names never set because of 1 to 3.

New checks: an idle tank cools (red at the head: 40.0 against 33.67), and params changed in place are followed (three red at the head, null arm green).

Also gone from the head: 'single-zone valve: the slab receives exactly what the tank delivered' and 'the stiff case genuinely exercises the subdivision' (the exact step needs none there). 24 combi checks of the base are gone from the head. They name the one-node store, which the design removes; I read their names, not whether each has a successor.

# Not mine, but moved by product.diff

Run on the head and on the head with both diffs. New failures, all by name:
- `tests/guard_pins.py:11781` pins `REFERENCE_BASIS == 6`; `tests/features_surface.py:1470` has 6.0 as the current basis; the ledger entry `@module.CONST.d6d5f3b1` quotes it.
- `tests/features_model.py`: `("zone_physics", "idle_tank_c")` is a new reader of the tank's room and must go into `_TR_DRIVERS` and `_TR_FOLLOWS` (2 checks).
- Mutation entries `nzone_substeps.CLAMP_DROP.497e0aeb` and `.49c27190` quote replaced lines.

At the head itself these suites also fail: `features_model.py` 16 and a crash (`_replay_step`), `features_surface.py` 8 and a crash (`_wood_share_vec`), `guard_pins.py` 2. Not judged. One of them says that all 192 group setups differ between a lone schedule and its batch row; for one and two zones I measured at most 2e-13 K.

# Note

The notice `valve_target_above_comfort` tells the user that "with a combi tank it can spend the hot water on doing so". The plan no longer does (row "target 30"). The sentence stands in six languages; not changed here.

# Commands

`PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=<base>`, one BLAS thread.

| Command | rc | Last line |
|---|---|---|
| `runs/tolerant.py tests/features.py`, base (one statement at a time, passes over a raise) | 0 | ALL 6440 FEATURE CHECKS PASSED |
| the same, head | 1 | 19 of 6416 FEATURE CHECKS FAILED |
| the same, head with an earlier state of the diffs | 1 | 3 of 6431 FEATURE CHECKS FAILED (the two stamps and the priced plan, since repaired) |
| `python3 tests/features.py`, head with both diffs | - | under way |
| `tests/physics_metamorphic.py`, head / with diffs | 1 / 0 | 1 of 38 failed / none |
| `runs/slice.py <mutant> <check>`, 13 mutants | 0 | each red, `logs/` |
| `tests/structure.py`, with both diffs | 1 | every metric in budget; `recorded_at` is no ancestor of main, as at the head |

`runs/slice.py` runs only the statements a check needs; the mutants were run with it, not in the whole script.

| `mypy zone_physics.py`, head / with diffs | 1 / 1 | the same 2 errors in both (`self.circuits.share` and `.masses` may be None, head lines 696 and 698) |

Not run: the plain script at the bare head (it stops at the first crash), the full gate, the goldens, the mutation ledger.
