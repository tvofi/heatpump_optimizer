# D2-s1, audit round 13: thermal model identities (D2.M1)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 227 of 227 cells examined, 1 finding (low), 10 non-findings, nothing unfinished.

## Method

- `golden_identities.py` solves each golden scenario once, takes the plan the solver returned, reproduces its published
  room track (to 1.1e-14 K) and runs four identities on it.
- `synthetic_identities.py` runs the 7 parity inputs, the 5 buffer-cap layouts, and random states over plant options the
  golden scenarios leave at their defaults.
- `switch_back_slab.py` runs one coordinator cycle per layout and combi tank.
- Each has perturbation arms; the `.txt` files beside them are their output.

C1 (redispatched): examined, as part of the whole step.

## Finding

### D2-s1-01 (low, hygiene): One-zone houses: the scalar step and its batch twin differ in the last bits

On a one-zone house a chain of simulate_step ends on other floats than simulate_trajectory_batch for the same schedule: 8735 compared values differ over 5 of the 7 parity inputs, where the documented contract is equality to the last bit.

with_zone_temperatures writes the house slab as house_temperatures' mass-weighted mean, (c*T)/c, which for a single zone is not T in floating point. The scalar chain feeds that value back into its next step; the batch carries the node itself and only reports the mean. Behind a valve the difference reaches room and buffer, at most 2.8e-13 K. The published walk of a one-zone combi store that also charges below steps the scalar way, the objective the batch way (540 values differ). Not a BLAS effect: step law, gain and einsum are equal bit for bit, and two-zone houses differ in 0 values. A schedule alone and inside a batch also agree exactly, so the solver's gradient is not touched.

- Command: `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D2/s1/synthetic_identities.py --part parity`: `parity_one_zone_differing=8735`, `parity_two_zone_differing=0`,
  `parity_combi_walk_differing=540`, `parity_max_gap=2.842e-13 K`.
- Perturbation: `--perturb exact` takes every one of these to 0.
- Consequence: no user-visible number moves. The documented bit contract does not hold for one-zone houses.
- Seams: `grep -rn 'house_temperatures(\|with_zone_temperatures(' custom_components/heatpump_optimizer --include=*.py`
- Fix scope: Return the single group's own temperature from house_temperatures when there is one group; add one-zone unvalved and valved cases to the scalar/batch bit-equality test.

## Non-findings

- energy-conservation holds in all 50 golden cells: every store's enthalpy change equals inflow minus losses, the house nodes re-integrated by scipy expm. `golden_identities.py`: max residual 3.7e-13 kWh, 0 cells over 1e-9; +1e-6 K per step (--perturb energy) gives 1.5e-05 kWh.
- dt-invariance holds in all 50 golden cells to the integrator's first order. `golden_identities.py`: max error against 64 steps: 3.48 K in one 60-min step, 0.82 K in four 15-min steps; 0 cells fail to halve when the step is quartered; --perturb dt fails 5 of 5.
- power-monotone: more power lowers no store in 47 golden cells and total stored heat in none of 50. `golden_identities.py`: total worst 0.0 kWh. In the three two-tank cells the wood tank alone falls by at most 1.7e-3 K: the valve mixes two tanks to one temperature, so a hotter buffer blends in more of the cooler tank. --perturb monotone gives -0.19 kWh.
- store-bounds holds in all 50 golden cells. `golden_identities.py`: 0.0 K outside; --perturb bounds gives 731 K.
- batch-parity holds bit for bit on wood and coil inputs, and on every two-zone case of the other five inputs. `synthetic_identities.py --part parity`: 0 of the two-zone values differ (one-zone: D2-s1-01).
- buffer-cap-rate holds on all 5 layouts: a tank opened above the cap cools at its own rate, one opened below never passes it. slab_shunt is not a modelled layout and resolves to no_valve or single_tank_valve. `synthetic_identities.py --part cap`: 0.0 K; a state clamp (--perturb cap) gives 9.9 K.
- switch-back-slab holds in all 15 cells through the coordinator's own cycle, with and without a heat meter. `switch_back_slab.py`: 0.0 K between 15 min hot water + 15 min heating at 4 kW and 30 min heating at 2 kW; the whole draw booked as space heat (--perturb) gives 1.28 K.
- First law on plant options golden leaves at default (outlet ceiling, part-load derate, small tank, joined tanks, coil). `synthetic_identities.py --part fuzz`: max 9.8e-12 kWh over 4640 steps.
- Total stored heat after +0.25 kW on the same options falls by at most 9.2e-06 kWh, at a buffer near its ceiling that refuses the extra heat. `synthetic_identities.py --part fuzz`: -9.2e-06 kWh; under a part-load derate -1.7e-02 kWh, a full hot-water tank refusing its heat while the shared level lowers the space leg's COP.
- Under a part-load derate the heat both legs make never falls with more hot-water power. `synthetic_identities.py --part made`: least change 0.0 kW over 12000 samples.

Signals that were harness gaps, corrected before the runs above:

- A cold bound taken from the opening room temperature flagged a tank at 18.0 C above a 16.6 C zone.
- A dt criterion comparing 60 min with 4 x 15 min ignored that production sub-steps the hour itself.
- A residual that ignored the pump's outlet bound on a hot-water charge read 1.35 kWh.
- The slab harness first seeded the learner with a default state. Its remaining shift at 4 kW (1.7e-3 K on a valve house)
  is the house-loss scale learned in the same cycle (1.0 to 0.997), not the slab law.

## Coverage

| step | enumerator | universe | examined | not reached |
|---|---|---|---|---|
| D2.M1 | `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M1 '` | 227 | 227 | none |

## Exposure

None. Known open D2-s3-06 lies outside M1 and was not met. No leads.
