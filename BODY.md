Part 1 of R12-ONE-ENGINE (design 819eae91eb, review 5de7b8d89d): the plant's parameters read one list of zones, whether the house has one zone, two floors or stored zone groups. No plan moves.

`ThermalParameters.zones` is the stored groups, or what `legacy_zone_groups` makes of one zone or two floors. `zone_loss_bases`, `zone_heat_losses`, `house_heat_loss_base` and `envelope_thermal_mass` read it, so the zone forks in them go. A zone's loss is its own configured figure; only stored groups, whose shares are weights, divide the house's loss. `zone_temperatures` covers one zone and two floors too, `split_zones` runs over the list, and the card's learner rows (D1-141, 147, 148, 149, 152, 154) come from one function for the lower floor and the groups.

It stands on R12-SIMPLIFY-P08 (9e7ba119bd, which only drops three mutation records on top of the base the brief names) and cannot merge before it.

Not here, by the design review: `stored_splits`, `read_groups`, `reanchored` (D1-133, 415, 425, 426), `SplitZone.air_c` (D1-335) and `house_slab_c` (D1-383) are part 4's. The coordinator is not touched. `zone_table` in zone_solver.py can read `p.zones` for every house once this lands; the design gives that to R12-NZONE-SOLVER.

**Rules and constants added.** One rule: a legacy zone's loss is its own weight. Without it, taking the floor's share of the total moves some two-floor houses by a last bit (the check's null control counts them). No constant, threshold or gate.

**Remaining place that names the lower floor**: its learned ratio has its own store key and its own probe in the entry, so `split_keys`, `inputs_set` and `split_zones` compare with `LOWER`, and the card's row is named `lower`. A stored group may be called `lower`, so the id cannot serve as the key. A check covers that house.

## Combination matrix

Every row is a null, equal to the bit, so the one number of 25 December (bill, comfort, end heat) is the same on both sides for each, and the independent plant would play the same plan twice. It was not run for that reason.

| Setup | How the null was taken | Test in the tree |
|---|---|---|
| One zone, two floors: with and without a valve, wood tank, direct slab, hot water, combi, solar, tariffs | 57 captures of tests/env_drift.py, six of them `coord_*`, one with two zones | tests/golden.py; features_model.py, R12-ONE-ENGINE-P1 |
| One or three zone groups: no valve, valve, direct slab, wood tank, hot water, 6 h horizon | 7 golden scenarios with 1 and with 3 groups stored in them, solved on base and head | features_model.py: 1 and 3 groups over one zone and over two floors |
| Losses, masses, split zones and card rows: 20,000 random houses each of one zone, two floors and 1 to 6 groups, with and without probes, snapshots and freezes | dump of every figure on base and head | same section |
| Two floors with a learned ratio of 1.4 on 9 samples | | loads, publishes the ratio, saves the same bytes (review note 4) |
| A group called `lower`; a group nothing reads; one stored group | | same section |
| Actuators, heating or cooling, the other optional sensors | none is read by the changed functions | tests/generality_matrix.py: output and ledger equal on base and head |

## Head

1ddb1da33f2b6f308417bd1cb553607bc7cea85b

## Mutation proof

`PROOF custom_components/heatpump_optimizer/thermal_model.py:649 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

By hand, 39 mutants of the added lines of the four files. 38 turn a check of the section R12-ONE-ENGINE-P1 in tests/features_model.py red. The other, `envelope_thermal_mass` returning nothing, stops tests/features_inputs.py with a TypeError.

## Null control

On the base with the new checks written: the per-zone loss check reads empty lists for one zone and two floors, the zone temperatures are empty, and the rest stop at the missing `split_keys`. The bit check has its own control: a floor's loss taken as its share of the total moves more than 100 of 2,000 two-floor houses.

## Unpinned sites

Each is pinned by mutation-autofix; the check that kills it stands in R12-ONE-ENGINE-P1 of tests/features_model.py unless named.

- `custom_components/heatpump_optimizer/learner_progress.py:274 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the KeyError on the card row of the lower floor).
- `custom_components/heatpump_optimizer/learner_progress.py:285 BOOLOP`: pinned by mutation-autofix (killed by hand; the lower floor is off without a probe, on one zone and beside groups).
- `custom_components/heatpump_optimizer/thermal_model.py:628 RETURN_DEL`: pinned by mutation-autofix (killed by hand; every check of the section).
- `custom_components/heatpump_optimizer/thermal_model.py:649 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the per-zone loss check).
- `custom_components/heatpump_optimizer/thermal_model.py:656 GUARD_OFF`: pinned by mutation-autofix (killed by hand; the per-zone loss check).
- `custom_components/heatpump_optimizer/thermal_model.py:668 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the per-zone loss check).
- `custom_components/heatpump_optimizer/thermal_model.py:674 RETURN_DEL`: pinned by mutation-autofix (killed by hand; tests/features_inputs.py stops with a TypeError).
- `custom_components/heatpump_optimizer/zone_groups.py:547 GUARD_OFF`: pinned by mutation-autofix (killed by hand; the zone temperature check).
- `custom_components/heatpump_optimizer/zone_groups.py:549 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the zone temperature check).
- `custom_components/heatpump_optimizer/zone_learning.py:74 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the split key check).
- `custom_components/heatpump_optimizer/zone_learning.py:79 RETURN_DEL`: pinned by mutation-autofix (killed by hand; the split zone check).
- `custom_components/heatpump_optimizer/zone_learning.py:88 BOOLOP`: pinned by mutation-autofix (killed by hand; the split zone check).

## Figures

- 57 captures equal to the bit on base and head: `python3 tests/env_drift.py --capture . <out>.json --all`
- class_excess_loc 15519 to 15515, module_excess_loc 19951 to 19947, recorded: `python3 tests/structure.py`
- Architecture score, base to head: dS +0.0000 NULL over every metric but `hub_solve_writes`, which does not finish on the base (Red checks): `python3 tools/audit/archscore/score.py --diff`

## Red checks

All of these are red on the base too.

- `tests / mutation` and the check "the unpinned total may only fall" of tests/entities.py: 989 unpinned sites on the base against a cap of 779, 1001 here. The 12 added are listed above; mutation-autofix pins them. The cheaper detector is `ci_predict.py`, which names them at no standing cost.
- tests/stress.py: the evaluations of the softplus threshold (3410 against 3646, the same two figures on the base) and the recorded memory peaks. Found by running the script on the base; no cheaper detector exists.
- tests/entities.py and tests/arch_score_head.py were killed for memory on a 16 GB box, as entities.py was on P08's head. entities.py had printed 3570 lines, with the one red named above; its checks after that point are not measured here. The likely cause is the scorer: `hub_solve_writes` of `tools/audit/archscore/score.py` passes 7 GB on the base alone and takes about a minute per tree on main and on the merge base ab7f45c2ad. On the base's first-parent line the first commit past 4 GB or 100 s is the merge 3db5c27dde (R12-NZONE-LEARNER). Every branch that holds it will meet this in the architecture gate.
- tests/generality_matrix.py, which the gate does not run here: 30 rows red on the base with the same output, none at the merge base. In 20 of them the house's loss reads another value than the row sets.
- `check scopes`: seat D5 s10 holds 4522 units against 4500, on the base too. No file of this change is in s10, and 69b4891c does not touch s10, so the scopes are untouched.
- `merged tree`: tests/features_cycle.py and tests/features_frozen_budgets.json conflict with main, on the base in the same two places. This change touches neither file, so the merge is left to the branch below.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
  Third-party: none
