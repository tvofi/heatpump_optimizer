9 product, 8 test

# judge-brc-features-model: head 820242c65bb0, base a5b4956115a9

The counts are failing checks of tests/features_model.py, the crash included. The 9 product checks come from four faults (P1, P2, P3, P6). Three more faults (P4, P5, P7) were found beside them and turn no check red at the head. product.diff repairs all seven, with no case for a kind of house. With product.diff and tests.diff the whole script passes: 1186 checks, rc=0.

**The physics of the new engine itself is right.** Base and repaired head over 640 random houses, 24 h in steps of under 2 minutes (harness/laws.py): room and slab within 0.04 K in every kind of house with one circuit a zone, and within 0.11 K with two circuits and no valve. The exception is the open item below, two circuits behind a valve. What is wrong is the lone step (`simulate_step`), a second writing of the engine's law made for speed in 01c4a99ce8, a commit whose message gives no reason for what it changes.

## 1. Findings on the product, worst first

"Lone step" is what the reference thermostat, sysid and the learners' replays call. The plan itself uses the batch, so P1, P2 and P4 do not move the plan; they move what the plan is compared with and what is learned.

**P1. A zone with two circuits and no valve loses the heat of every circuit but the first.** `_step_unvalved_1z` in zone_physics.py takes `q_list[0]`.
Who: one zone, radiators beside a floor loop, no mixing valve. 24 h at -10 C on 1 kW: room 16.64 C, the batch 17.91, base 17.90. The reference thermostat at -5 C draws **71.28 kWh a day, base 35.27**, so the published saving is far too high in such a house.

**P2. The lower floor never feels the outdoor air.** `_eval_small_tuples` keeps one column of the air's gains where the house has two zones and no slab.
Who: radiators on both floors, no valve, in hours without wind and rain. 24 h at -10 C: 16.55 / 18.25 C, batch and base 15.75 / 17.11. Reference 34.29 kWh a day against 35.63.

**P3. The tank of a house without a valve no longer cools.** `_unvalved_flows` (`stood = buffer`), and the lone step the same. Before 01c4a99ce8 the line took the standing loss off; the approved design (R12-ONE-ENGINE, section 3) says this tank cools.
Who: every house without a valve. Two zones, 45 C, 48 h: 45.00 C, base 31.67, closed form 31.69. A 750 l tank keeps 5.2 kWh that a real one loses. Rooms do not move; the tank figure shown and predicted does. In one zone the base held the tank still too, so cooling there is new and is what the design asks for.

**P6. The hot-water target shown for a combi tank is the tap's, not the tank's.** published_plan.py `dhw_plan_info` reads `dhw_setpoint`. Section 3 of the combi design moves "the published target" to `dhw_tank_setpoint`; the code had moved to another file and the change was lost.
Who: combi tanks with a coil. User's number 45 C: shown 45, tank held at 50.0 (coil 0.85) or 55.3 (coil 0.75).

**P4. Zone groups without a valve: the house's slab is averaged by floor area in the lone step, by mass in the batch.** `_pack_unvalved_state`. Up to 0.57 K after one step. The groups' own temperatures are right.

**P5. Floor heating above radiators: the slab track opens at a slab the house does not have.** `house_tracks`. First figure 22.0 C, the next 24.9; base opens at 25.0. A display fault of one point.

**P7. Latent: a model edited in place answers for the old house.** `_prepared_plant` compares the parameters with themselves. Loss set to 0.4 after a step: 20.744 C, a fresh model 20.134. Nothing in the product edits a model in use (every in-place write was recorded over a full run: construction and memo fields only), but tests do.

P1, P2, P3 and P4 together: the lone step against the batch over 4500 random houses, differing by more than 1e-9 K: base 0, head 380, repaired 0.

### Open, not repaired here

- **Behind a valve, a zone with two circuits gets too hot a curve.** Asked for 21.0 C the engine settles at 25.3 (one zone, -15 C) and 23.2 (two zones). This is finding F1 of probe/pre-t-patch-brc-dead-tests, confirmed here on its own oracle. No check of features_model.py sees it. It should be repaired before the merge.
- `space_flow` is still a parameter of `simulate_step` and a field of `WeatherSeries`, and nothing reads it. Base scaled the draw by it. Nothing in the product sets it on either tree, so no house feels it.
- Two zones with two circuits each: the reference thermostat draws 35.82 kWh a day at the head and 36.26 on the base, after the repairs too. The head's demand law splits the slab's part from the radiators'. Not judged.

## 2. Every failing check

| check | verdict | why |
|---|---|---|
| a colder room ends every buffer colder | product P3 | 0.0 K in both houses without a valve |
| every one of the 144 D12 rows | product P3 | the same tank, in the rows without a valve |
| first-law energy balance, 9 layouts (physics_metamorphic.py) | product P3 | the ledger books a loss that the tank does not lose |
| physics metamorphic oracles subprocess | product P3 | reports the line above |
| 120 random houses step as they did | product P3 | all misses are the tank, in houses without a valve |
| radiators and radiators: the state sysid starts from stands still | product P2 | 0.0123 K a step |
| radiators and radiators: the reference thermostat holds | product P2 | -0.032 / +0.045 K |
| radiators beside floor heating, one zone: the reference thermostat holds | product P1 | +0.079 K, slab -0.97 K |
| every dhw_setpoint read is on the allowlist | product P6 and test | one reader is wrong; the other, `legionella_notices.ceiling`, is the design's `check_ceiling` under its present name |
| a lone step takes the ceiling's limits once (2 checks) | test | counted at a name the lone step no longer calls. It now takes them once per step length and house; the check says so and counts it |
| no derate takes no factor ... a step takes one COP | test | counted at `_batch_cop`; the lone step asks `compute_cop`, once |
| no function outside the named few reads the one slab | test, red on the base too | three functions of the lone step itself, which the rule exempts |
| #4929, #4930 through the coordinator | test, red on the base too | radiators have no slab to seed. The waiting repair's text is used |
| options-edit census, 39 of 40 | test | the coil's effectiveness acts on combi stores only. The default houses are asked for 39, and the 40th is checked where it acts: 0.85 to 0.70 with a combi store, 1.0 and unmoved without |
| tank_levels, 4 answers x 5 probe shapes | test | compared four fields with two figures; all 20 pairs are right |
| crash: `coordinator._replay_step` | test | the function is `thermal_learning.replay_step`. Behind it nothing else fails |

The base run to its end has 7 failures and 10 crashes of its own, all known from probe/pre-t-features-model-red.

**The waiting repair (features-model-red).** It does not apply to the head as a patch. Most of it is already there. Left were the #4929 text, the one-slab list and the direct-slab balance; tests.diff has all three. The head's product does hold the direct slab at target: 21.000 C in nine cases (harness/dslab.py), so that finding is cured.

## 3. New checks, each red without its repair (harness/mutants.txt)

- The lone step is the batch's first step in 720 random houses, within 1e-11 K. The rounding this allows: at most 20 products of figures under 60 in another order, 2.7e-13 K a sum. **The older checks "the batch is the scalar walk to the bit" compare nothing any more**: the walk is now a row of the batch, which is how P1, P2 and P4 stayed unseen.
- The former step and the engine are one law: walked in steps 8 times shorter they come at least 4 times closer, in 60 random houses. The batch had widened the older check from equality to 0.5 K and kept "to the bit" in its name; the name now says what it does, and this check does the work. No tolerance was loosened.
- The idle tank cools by its own loss; an edited model answers for the edited house; the slab track opens at the upper slab; the direct slab's balance.

## 4. Cost

Architecture ratchet (structure.py): the same single line red as at the head (`recorded_at` is not an ancestor of main). The lone step of one zone takes 9 microseconds instead of 6; two zones 9, unchanged.

## 5. Commands

All with PYTHONPATH=tests/hastub, GOLDEN_MODE=drift, GOLDEN_REF=the base. `through.py` runs the script statement by statement and goes on after a crash or an early exit.

| tree | command | rc | last line |
|---|---|---|---|
| head | `through.py tests/features_model.py` | 0 | 15 of 1178 FAILED, THROUGH crashes=1 |
| base | the same | 0 | 7 of 1163 FAILED, THROUGH crashes=10 |
| head + product.diff + tests.diff | `python3 tests/features_model.py` | 0 | ALL 1186 FEATURE CHECKS (MODEL SEAM) PASSED |
| head / repaired | `python3 tests/structure.py` | 1 / 1 | one FAIL line each, the same |
| base / head / repaired | `harness/parity.py 4500` | 0 | differ 0 / 380 / 0 |
| repaired | `harness/mutants.py` | 0 | 7 mutants, each red; null 0 fail |

through.py ends with rc 0 whatever failed; its count is in the line. The three complete logs are in logs/. `git apply --check` of each diff on the head: clean.

## 6. Not run

- Any other test script with these diffs, the goldens, mypy, the mutation gate. P3 moves the tank track of houses without a valve, so goldens recorded at the head may move.
- The effect of P1 and P2 on what sysid and the learners settle at: only the reference thermostat was measured.
- Real houses with these layouts were not counted.
