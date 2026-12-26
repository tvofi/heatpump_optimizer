A floor-return reading was judged by a floor surface's limit on every loop, and the notice was raised from readings taken while the sensor was not reading its loop. Round 2: the limit is now lifted only where the slab store the model holds really is a radiator loop's.

Closes #4929
Closes #4930

Built on handoff/r12-outside-learn-freeze (a31ceba5). That branch has two later commits, which are not in here.

## Head

982f06e64c5a4637b6f1be91150126c4fda0f89d

It merges main 959b258ff49d51b2a8e3d45f9c74910b8077b85f (2026-12-26 UTC) into db4ead97b3: the base branch conflicted with main in one line, the total of the frozen `tests/features.py` in `tests/features_frozen_budgets.json`, now the merged file's own count, 105922. This part's own change is `git diff a31ceba5 db4ead97b3`; the merge adds nothing else.

## What changed since the reviewed head 8c3ba902

- Finding 1 and 2: `above_room_limit` compares the slab mass the model holds with the mass a radiator loop of this house has (`presets.radiator_loop_mass`, the expression `derive` already used, now one function both call). "Radiators" with the derive switch off keeps a floor's mass, so 12 K, the refusal and the notice stay as at a31ceba5.
- The limit also stays where the model sends the pump's heat past the slab store: zone groups, and a two-zone house with radiators on both floors. A reading there adds heat to a store nothing fills. This was not in the verdict; the closed loop below showed it.
- `EntryConfig.lower_floor_emitter` is gone again: `presets.preset_from_config` already reads the answer.
- Notice, field help (six languages) and README say when the radiator setting lifts the limit, that deriving replaces hand-entered thermal values, and what to do with radiators on both floors.
- Note "matrix": rows for the source of the slab values are below. Note "vacuous-half": the no-answer half now runs on an empty configuration. Note "shared-lines": the coordinator lines are unchanged in number and place; `loop_of` takes the configuration and the thermal parameters, and both calls keep `*loop`.
- The #4930 repair is untouched.
- The checks moved to `tests/features_model.py`, where the freeze rule of `tests/entities.py` places them.

## Rules and constants added

No new constant.

- `radiator_loop_mass`: the reading is priced as heat in the store's mass, so hot radiator water is true only of a store no heavier than that loop. Without it finding 1 returns.
- `fed` in `above_room_limit`: a store the pump's heat never enters cannot hold what the reading says. Without it zone groups and two radiator floors get phantom heat.
- `set_aside`, `loop_of`: unchanged from round 1.

## Combination matrix

| setup | limit | against a31ceba5 | evidence |
|---|---|---|---|
| floor, any source of slab values, or no answer | 12 K | same | check "#4929 null" |
| radiators, derive switch off, default 5.0 or a stored floor mass | 12 K | same, bit-identical closed loop | check through `_preset_save`, and through the coordinator |
| radiators, derived, one zone | none | used, no notice | closed loop, check |
| radiators, a typed mass no heavier than the loop's | none | used, no notice | check |
| radiators below, floor above, two zones, derived | none | used, no notice | closed loop, check |
| radiators on both of two floors | 12 K | same | the model puts no pump heat in the store; check |
| zone groups, any emitters | 12 K | same | the groups hold their own heat; check |
| hot-water run, defrost, space pump stopped | as in force | reading unused as before; notice neither raised nor cleared | #4930 checks |
| sensor unreadable, or none | n/a | same | #4930 null |

Heat sources, valves, buffer tanks, actuators, cooling and the other optional sensors are not read by `above_room_limit`, `judge` or `refusal`. On the two rows whose limit is lifted they were not run in the closed loop, and `tests/generality_matrix.py` configures no floor-return sensor.

Consequence for #4929: a correct radiator return above 12 K is still refused and named with radiators on both floors of a two-zone house, with zone groups, and where the slab values are a floor's. Those rows behave as today by the owner's no-setup-worse rule.

## Closed loop in an independent plant

The reviewer's harness, 48 h, re-planned hourly. Ported to the new arguments, with a start-temperature shift and one number added: bill net of end heat, plus the product's comfort terms at its own weight. Two-zone rows use a companion with a two-zone plant. Before is a31ceba5's 12 K limit. A pair is one start temperature. The multi-start runs are from this change before the merge; at the head the runs at the unshifted start were repeated for every row and gave the same figures.

| setup, weather | pairs | score change, mean (sd of the change) |
|---|---|---|
| radiators, slab 5.0, sensor correct, cold and mild | 1 each | 0, bit-identical |
| radiators, slab 5.0, sensor 8 K high, cold and mild | 1 each | 0, bit-identical |
| derived, one zone, correct, cold | 5 | -0.63 (0.29) |
| derived, one zone, correct, mild | 5 | -0.05 (0.09) |
| derived, radiators below floor, correct, cold | 3 | -0.89 (0.05) |
| derived, radiators below floor, correct, mild | 3 | -0.09 (0.15) |
| derived, one zone, sensor 8 K high, cold | 5 | +0.91 (0.33) |
| derived, one zone, sensor 8 K high, mild | 5 | -0.03 (0.19) |
| derived, radiators below floor, sensor 8 K high, cold | 3 | +1.04 (0.19) |
| derived, radiators below floor, sensor 8 K high, mild | 3 | -0.12 (0.10) |

The scores are about 85 in the cold and 35 in the mild rows. No derived row above spends an hour under the minimum, before or after.

**Open for the reviewer: a misplaced sensor on a derived radiator loop costs about 1 % more in the cold, in every pair.** It is not a supported install: the field help tells the user not to enter the heat pump's return. It cannot be told apart by level: 8 K above a correct radiator return is another load's correct return. Refusing it means refusing the correct sensor, which is #4929. The loop's small mass bounds the harm.

With the limit lifted on two radiator floors the misplaced sensor's change ranged from -4.1 to +17.7 in the cold and a correct sensor gained nothing systematic; that row now keeps 12 K.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant '<site>' --cmd 'python3 tests/features_model.py'` at the head:

- `PROOF custom_components/heatpump_optimizer/presets.py:231 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/slab_seed.py:63 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/slab_seed.py:60 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

Before the merge the same command also gave PROOF for `coordinator.py:5903 LINE_REVERT`.

By hand, each run against this change's checks: the mass condition replaced by `True` fails 2 of 8 checks; `fed` removed fails 1; the emitter condition replaced by `True` fails 1.

Of the 33 mutants `--list` draws in `slab_seed.py`, `presets.py` and `coordinator.py`, 32 fail this change's checks. The other, `presets.py:239 LINE_REVERT`, writes the same expression back (equivalent).

## Unpinned sites

- `custom_components/heatpump_optimizer/accuracy.py:286 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/accuracy.py:535 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/arbiter_record.py:156 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:6090 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:8983 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/dhw_learning.py:712 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:179 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:210 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/frost_hold.py:175 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/presets.py:177 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/presets.py:182 CLAMP_DROP`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/presets.py:182 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/presets.py:231 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/slab_seed.py:60 CMP_BOUND`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:63 CMP_BOUND`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:64 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:69 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:74 CMP_BOUND`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:74 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:100 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:102 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:104 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:115 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:117 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:127 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:127 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:141 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:142 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:152 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`
- `custom_components/heatpump_optimizer/slab_seed.py:152 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_model.py`

## Null control

At a31ceba5 a 38 C return at a 21 C room is refused and named on every loop, and a 48 C hot-water run raises the notice. Here the floor row is unchanged (22.0 C slab, notice raised), and the switch-off radiator row equals it.

## Figures

- architecture score, dS: `python3 tools/audit/archscore/score.py --diff a31ceba5 HEAD` prints +0.0000
- structure ratchet, no budget changed: `python3 tests/structure.py`
- scoped scripts: `python3 tests/closure.py select --diff origin/main`
- golden drift: `GOLDEN_MODE=drift python3 tests/golden.py`

Every script the scope names at the merged head was run there and exits 0, `tests/stress.py` excepted (## Red checks). Golden drift reports no unclaimed drift and no stale claim.

## Red checks

- `mutation`: predicted red on the sites under `## Unpinned sites`; the cheaper detector is `tools/pr/ci_predict.py`, which named them. The pins of the lines this change rewrote are removed.
- `tests/stress.py`: over its recorded-cost budget on `winter/tariff+cycle` (256.8x against 207.3x) and `winter/tariff+pv+cycle` (256.8x against 212.0x) on this box. Round 1 reported this failure on the base as well; the base was not re-run here. No solver file is touched, and CI's runner is the measurement that counts.

The red history was not read in this box.
- `tests / mutation` at 982f06e64c5a: red by construction on the 43 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
