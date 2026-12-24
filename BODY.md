Group `R12-MOVE-M2-SOLVE-PIPELINE` part P5 (`ADR-R12-041`, finding D9-s2-01): the payload carries each planned step once.

The coordinator's payload held every planned step four times: in `schedule`, in `dhw_schedule` and in the `forecast` of each plan. It now holds one `horizon`, a column per series on the solve's own unrounded value, built by `published_plan.plan_horizon`. `plan_rows` (new, pure) projects the four row lists, and an entity asks the projection where it read the key. Every published attribute keeps its name, rows, order, rounding and unrecorded flag. The recorder half of the finding does not hold at this base: the three attributes are unrecorded already, so what falls is the payload's size and the row dicts it keeps alive.

The code is the approved prototype (`design/r12-move-m2-solve-pipeline` at `4c03bf2c1a4ddc3aa11b41c8923af9eaa83ef24e`, `proto/P5.patch`) carried onto P1's handoff, with these changes:

1. The `schedule` rows end with the shortest of all their series, zones and solar gain among them, as the base's did. The prototype left those two out; the approval asked for a check or a reason, and the check drives both.
2. The `dhw_schedule` rows end where the tank's temperature series ends, as the base's did. P1's exact-value check of `tests/features_plan.py` found the prototype publishing a step more, at 0.0 degrees.
3. `heat_pump_on` asks `plan_step_runs` only inside the power series, so a short plan raises nowhere (the approval's second note for the builder).
4. The sensor's forecast is looked up in `plan_rows.FORECASTS` by the plan's own key instead of by an attribute per class. This takes back the five lines by which `sensor.py` had raised `module_excess_loc`.
5. Three strict typing errors of the prototype are gone, the one `type: ignore` with them.

`notifier._comfort_cause` is gone: the coldest step's reason is read from the same index as its temperature. Its three checks in `tests/features.py` now drive `_comfort`: a payload with no horizon, another step's reason, an empty reason.

## Head

`9d94d8cf0c988d6a25c64a500bc85ce805131bed`, stacked on `837d6856bbb3d4d61589b632c4b58d66f3542f25` (`handoff/r12-fix-m2-p1`), which merges first and is itself stacked on `324ee832aae81a54ce0133ea46cbb16ec9301b94` (`handoff/r12-batch-a`). Until they merge, a diff against main carries their changes.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 837d6856...HEAD --mutant 'custom_components/heatpump_optimizer/published_plan.py:228 LINE_REVERT' --cmd 'python3 tests/features_plan.py'`:

    PROOF custom_components/heatpump_optimizer/published_plan.py:228 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

By hand, one edit at a time in a copy of the head, with the R12-MOVE-M2 section of `tests/features_plan.py` run alone. Each is killed:

- `plan_rows.py`: the hot-water fill in `schedule`, the one-decimal tank temperature, the unrounded power in `dhw_schedule`, the cut at `schedule_steps`, each half of the condition on a `dhw_schedule` row, the two-decimal rounding, `heat_source_price` dropped and always present, the two forecasts swapped, `horizon_of` returning nothing.
- `published_plan.py`: the known-price, solar and displace fills, each of the six series in `schedule_steps` left out, the room column read one step early, the two reason columns swapped, the bound on `heat_pump_on`, `heat_source_price` never copied, every early return and return.

In `tests/entities.py`, five `sensor.py` mutants applied together, each named by a check of its own:

- `sensor.py:1037 RETURN_DEL`: "the deprecated sensor still publishes exactly what it shipped"
- `sensor.py:1070 RETURN_DEL`: "the companion publishes the step count as an integer"
- `sensor.py:1296 GUARD_OFF`: "one DHW heating step is a period, not periods (#284)"
- `sensor.py:2031 RETURN_DEL`: "UX-7: waiting_for names why: no plan yet, or a plan that does not run the room"

The fifth, `sensor.py:1487 BOOLOP`, was then applied alone: `tests/plan_view.py` stops on its own next-slot census with an IndexError.

In `tests/features.py`, `notifier.py:131 GUARD_OFF` fails "a payload with no horizon says nothing", and `cause or None` cut to `cause` fails "an empty reason is no cause" (those checks run alone).

## Null control

The base publishes the same rows. `proto/payload_probe.py` of the design ref runs one real solve per setup and hashes the payload with the rows projected back into the four old keys, without `solve_time_ms`. The hash is equal at the base and here in every setup below, and differs between setups whose plans differ. The exact-value check P1 added stands with its literals unchanged: it now reads the rows through `plan_rows`.

The failing test at the base: the payload at the default horizon is 78,389 bytes there and each planned step's time stands four times in the four old keys; here 31,926 bytes and once. The check asks for under 50,000 and once.

## Figures

Base is `837d6856bbb3d4d61589b632c4b58d66f3542f25`, so each pair is P5 alone, 2026-12-24.

- `python3 payload_probe.py <tree>` (design ref, `proto/`), base and here:

| setup | hash, base | here | bytes, base / here | plan row dicts held, base / here |
|---|---|---|---|---|
| single zone, hot water | 8d7386da71ebe9c5 | equal | 80,448 / 32,483 | 391 / 7 |
| two zones | ea9fc3d4fe729f33 | equal | 85,229 / 36,986 | 391 / 7 |
| no hot water | aa80e3a6d6b5dee2 | equal | 69,751 / 27,218 | 291 / 3 |
| combi store, active (`manual` valve, 500 l) | 22be375fa1c52780 | equal | 82,390 / 34,415 | 396 / 12 |
| heat meter, pump and house power configured, unread | 9e78f1e93b39874b | equal | 80,445 / 32,479 | 391 / 7 |
| duty mode observe | 8d7386da71ebe9c5 | equal | 80,448 / 32,483 | 391 / 7 |

  The row dicts left are the plans' slots. The one-digit differences in bytes between runs are `solve_time_ms`.
- Rows built, by the design's count and not measured here: 1536 a cycle at the base, 2304 here, all short-lived; the design review ruled on it.
- `python3 tools/audit/archscore/score.py --diff 837d6856`: dS +0.0000, NULL, as the design expected of P5.
- `python3 tests/structure.py`: passes at both ends; no metric moves. No budget is changed.
- `python3 tests/typing_ruler.py` under `HPO_TYPING_PYTHON`: passes; no error and no `type: ignore`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: holds, `plan_rows` listed in the plan seam beside `published_plan`.
- `python3 tools/pr/ci_predict.py --base 837d6856`: no red predicted, 21 unpinned sites (`## Unpinned sites`).
- The scoped gate, `GATE_SCOPE=auto GATE_SCOPE_BASE=837d6856 GOLDEN_MODE=drift GOLDEN_REF=837d6856 ./tests/run.sh`, split by `tools/ci/shards.py plan` into its four fast shards and `RUN_PART=arch`: MODE SCOPED, 40 scripts to run, 4 scoped out, and each exits 0 in its last run. Shard 2 and the arch part ran at this head. Shards 1, 3 and 4 ran at the commit before the six fixtures took their three keys, the only difference; there `tests/env_drift.py --all` failed on those fixtures' structure alone, and it passes at this head, as do `tests/entities.py`, 3312 of 3312, and `tests/features_plan.py`.

Goldens: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor` and `coord_two_zone` lose `data/schedule` and `data/dhw_schedule`, both `[]`, and gain `data/horizon`, `{}`. They are claimed by name in `tests/golden/claimed_drift.txt`. The design left the fixtures alone; `tests/env_drift.py --all` refuses that ("6 COMMITTED FIXTURE(S) ARE STALE", structure), so the six files take exactly those three keys by hand. Nothing was re-recorded, no number in them moves, and the same run then exits 0. This departure is raised here for the reviewer.

Every reader of the four keys, by `git grep -nE '"(schedule|dhw_schedule|space_plan|dhw_plan)"'` over the package: `sensor.py`, `binary_sensor.py`, `notifier.py` and `diagnostics.py`, all changed here. The entity attributes and the option groups of the same names are not payload keys.

Combination matrix (D12): the table's six setups; an install that sets none of these keys publishes equal rows in each.

`tests/closures.json` gains `plan_rows.py` in the 28 closures that hold one of its four importers. They were added by that rule and not measured by a trace here; CI's closures lane measures them. 25 ledger records of lines that no longer exist are deleted.

`dev/audit/harnesses/r10_diag_ages_export.py` and `r10_channel_running_rule.py` build a payload by hand; they now carry the horizon beside the old keys and so run on either tree.

## Unpinned sites

`tools/pr/ci_predict.py --base 837d6856` lists these. Each is killed by the script named, left to `mutation-autofix` to record:

- `custom_components/heatpump_optimizer/notifier.py:131 GUARD_OFF`: killed by `tests/features.py`
- `custom_components/heatpump_optimizer/plan_rows.py:21 RETURN_DEL`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/plan_rows.py:30 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/plan_rows.py:44 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/plan_rows.py:50 BOOLOP`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/plan_rows.py:56 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/plan_rows.py:70 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:94 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:98 BOOLOP`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:99 RETURN_DEL`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:125 BOOLOP`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:125 CMP_BOUND`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:135 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:137 RETURN_DEL`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:142 GUARD_OFF`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/published_plan.py:162 RETURN_DEL`: killed by `tests/features_plan.py`
- `custom_components/heatpump_optimizer/sensor.py:1037 RETURN_DEL`: killed by `tests/entities.py`
- `custom_components/heatpump_optimizer/sensor.py:1070 RETURN_DEL`: killed by `tests/entities.py`
- `custom_components/heatpump_optimizer/sensor.py:1296 GUARD_OFF`: killed by `tests/entities.py`
- `custom_components/heatpump_optimizer/sensor.py:1487 BOOLOP`: killed by `tests/plan_view.py`
- `custom_components/heatpump_optimizer/sensor.py:2031 RETURN_DEL`: killed by `tests/entities.py`

Three are P1's, on lines this patch leaves as they are:

- `custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF` (`if TYPE_CHECKING:`): equivalent, since the name is false in every run.
- `custom_components/heatpump_optimizer/published_plan.py:206 RETURN_DEL` and `custom_components/heatpump_optimizer/coordinator.py:7730 GUARD_OFF`: killed by `tests/features_plan.py`, left to `mutation-autofix` to record.

The 69 below are neither of this patch nor of P1: a diff against main shows them while the batch is unmerged. Their own pull requests answer them, and `mutation-autofix` pins the killed ones.

- `custom_components/heatpump_optimizer/coordinator.py:510 RETURN_DEL`
- `custom_components/heatpump_optimizer/coordinator.py:970 CMP_BOUND`
- `custom_components/heatpump_optimizer/coordinator.py:970 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:975 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:1217 RETURN_DEL`
- `custom_components/heatpump_optimizer/coordinator.py:4792 BOOLOP`
- `custom_components/heatpump_optimizer/coordinator.py:4792 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4807 CLAMP_DROP`
- `custom_components/heatpump_optimizer/coordinator.py:4807 CMP_BOUND`
- `custom_components/heatpump_optimizer/coordinator.py:4807 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:4810 CLAMP_DROP`
- `custom_components/heatpump_optimizer/coordinator.py:6395 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:8617 RETURN_DEL`
- `custom_components/heatpump_optimizer/coordinator.py:8623 BOOLOP`
- `custom_components/heatpump_optimizer/coordinator.py:8623 RETURN_DEL`
- `custom_components/heatpump_optimizer/coordinator.py:8730 CMP_BOUND`
- `custom_components/heatpump_optimizer/coordinator.py:8860 CMP_BOUND`
- `custom_components/heatpump_optimizer/coordinator.py:8975 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:8977 GUARD_OFF`
- `custom_components/heatpump_optimizer/coordinator.py:10162 GUARD_OFF`
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`
- `custom_components/heatpump_optimizer/store.py:216 CMP_BOUND`
- `custom_components/heatpump_optimizer/store.py:222 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:231 RETURN_DEL`
- `custom_components/heatpump_optimizer/store.py:961 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:963 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:966 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:969 RETURN_DEL`
- `custom_components/heatpump_optimizer/store.py:1241 BOOLOP`
- `custom_components/heatpump_optimizer/store.py:1313 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:1316 GUARD_OFF`
- `custom_components/heatpump_optimizer/store.py:1367 GUARD_OFF`

## Red checks

No CI run exists for this head yet. The checks below failed on commits of the pull requests this head is stacked on, before this patch existed, and are theirs to answer. None is raised by this patch, and the cause of each was not read here:

- `arch-score / arch-score` at `1a9285d3d9`
- `gate` at `03d67b1989`, `1a9285d3d9`, `211b961299`, `27a0780521`, `30cde02f13`, `3fc2b8a5dd`, `7174152c91`, `722c2052be`, `7b9f96e939`, `a12036a496`, `ab8f1d389f`, `c70ca3d1a8`, `c93e036913`, `e3bcf5b88e`
- `governance / instrument-self-tests` at `30cde02f13`
- `governance / wave-script` at `30cde02f13`, `c70ca3d1a8`
- `pr-contract / pr-contract` at `03d67b1989`, `e3bcf5b88e`
- `tests / closures` at `03d67b1989`, `3fc2b8a5dd`, `e3bcf5b88e`
- `tests / fast (3.14, 2/4)` at `b0c9bc5c12`, `c93e036913`
- `tests / fast (3.14, 3/4)` at `211b961299`
- `tests / fast (3.14, 4/4)` at `ab8f1d389f`
- `tests / mutation` at `03d67b1989`, `1a9285d3d9`, `7174152c91`, `a12036a496`, `b0c9bc5c12`, `c93e036913`, `e3bcf5b88e`
- `tests / nightly-status` at `1a9285d3d9`, `30cde02f13`, `3fc2b8a5dd`, `7174152c91`, `7b9f96e939`, `a12036a496`, `ab8f1d389f`, `b0c9bc5c12`, `c93e036913`, `da253ec1f3`
- `tests / replay` at `a12036a496`

What this patch can say of them is what it ran itself: the scoped gate (`## Figures`), and `tools/pr/ci_predict.py --base 837d6856` predicts no red. The cheaper detector for all of them is that pair, run before a handoff. `tests / mutation` will be red here until `mutation-autofix` pins the killed sites under `## Unpinned sites`.

## Approval

This patch changes no policy file. `dev/governance/dimensions/D15.md` is in a diff against main only through the batch (`56c597df98`, R12-HARN-D15-REPLAY), and its approval belongs to that pull request. None is claimed here.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
