Group `R12-MOVE-M2-SOLVE-PIPELINE` part P1 (`ADR-R12-041`): the solved half of the payload is built outside the coordinator.

`published_plan.py` (new) takes a plan, the running action and the few settings a view is drawn with, and returns the solved slice of the payload, or the not-run one. `plan_views`, `dhw_confidence_band`, `solved_payload`, `unsolved_payload` and `plain_types` leave `coordinator.py`, whose `_build_data_dict` spreads the returned slice. No published value changes and no entity changes. The production code is the approved patch (`design/r12-move-m2-solve-pipeline`; the P1 patch is the same at `32d7aaa00049` and at `0091184a`) with one comment more and the base's own change to the not-run half carried into it: `unsolved_payload` reads `dhw_heating_active` off the running action, because a boost runs without a plan.

The approval's conditions:

1. Structure and architecture score were read at the base and here before the handoff; no count rises (`## Figures`). The first cut of the patch raised `layer_violations` from 2 to 4 and `unloaded_package_imports` from 0 to 1. The module now names the solver's result and the accuracy record in annotations only, and the coordinator's unused import is gone.
2. `tools/audit/archscore/planted/redteam/20b_hub_event_pkg_wrap.py` anchors on the coordinator's `class` line. The case is applied to a pinned older tree, so the anchor must stand there too; it stands once in both.
3. `tools/audit/classes/p2_fact_twice.py` judges `plan_views` in `published_plan.py`. `tests/entities.py` resolves the two payload halves in `published_plan`, through the merge sources `_build_data_dict` returns. `debugger.py`, `entity.py` and `payload.py` docstrings name the new functions.
4. `R12-SEAM-money-settlement` is not handed off, so nothing of it is carried here. Whichever lands second carries its change into `plan_views` and reads the payload comparison again. The exact-value check in `tests/features_plan.py` then shows that change as moved slots and totals.
5. The import check reads what a fresh interpreter has loaded, not the module's import lines.

## Head

`837d6856bbb3d4d61589b632c4b58d66f3542f25`, stacked on `324ee832aae81a54ce0133ea46cbb16ec9301b94` (`handoff/r12-batch-a`), which merges first. Until it does, this diff against main carries its changes.

The branch was cut from `fb6a588c058e4b158c722fd3b3b536848c872b94` and merges the final head of the actuation-step group, `aed63bc06e272d0a8fffcc3aec160b4be97c8530`, then the batch. Conflicts with the first, in `pump_arbiter.py`, `tests/features_actuation.py` and that module's pins, are taken whole from that head, since this patch touches none of them. Conflicts with the batch were two: `coordinator.py`, where this side's removal stands and the changed not-run half is carried as said above, and `tests/features.py`, where the converted lines stand. The files that differ from the batch are this patch's files and no others.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 740a5e5f...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:7729 LINE_REVERT' --cmd 'python3 tests/features_plan.py'`, taken on this patch over the batch's predecessor `740a5e5f5e578543ec35194c3b8c7b0c1f1e7742`; `git patch-id --stable` of the production and test changes is equal there and here:

    PROOF custom_components/heatpump_optimizer/coordinator.py:7729 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit (the line is 7730 at this head)

`python3 tools/audit/seat/mutant_run.py --diff 740a5e5f...HEAD --path custom_components/heatpump_optimizer/published_plan.py --max-mutants 200 --report-only`, with the new section of `tests/features_plan.py` run alone as its command: every drawn mutant of the new module is killed but one, `published_plan.py:27 GUARD_OFF` (`## Unpinned sites`).

The seven arguments and branches of the coordinator's call, each mutated by hand:

- `if not result` always true, `active` constant, `params` a default plant, `dt_hours` a constant 0.25, `dhw_accuracy` the room's record, `cooling` constant false: each killed by the check "the coordinator hands over its own step, plant, tank record, running action and cooling mode".
- `source_field={}`: killed by `tests/features_plan.py`, 1 of 392 failed: the check that a forecast row includes `heat_source_price` when a second source's cost exists.

## Null control

The base publishes the same payload: `proto/payload_probe.py` of the design ref runs one real solve per setup and hashes the whole published dict without `solve_time_ms`. The hash is equal at the base and here in every setup below, and differs between setups whose plants differ. The import check's control is the same reading of `optimizer` and of `accuracy`, which it reports as loading scipy and Home Assistant.

## Figures

Base is `324ee832aae81a54ce0133ea46cbb16ec9301b94`, so each pair is P1 alone, 2026-12-24.

- `python3 payload_probe.py <tree>` (design ref, `proto/`), base and here. The absolute values are this machine's and differ from the design's table; the comparison is what is claimed.

| setup | base | here |
|---|---|---|
| single zone, hot water | 8d7386da71ebe9c5 | equal |
| two zones | ea9fc3d4fe729f33 | equal |
| no hot water | aa80e3a6d6b5dee2 | equal |
| combi store, active (`manual` valve, 500 l) | 22be375fa1c52780 | equal |
| heat meter, pump and house power configured, unread | 9e78f1e93b39874b | equal |
| duty mode observe | 8d7386da71ebe9c5 | equal |

- `python3 tools/audit/archscore/score.py --diff 324ee832`: dS +0.0220, IMPROVES; `coord_footprint` 2513 to 2475, no other metric moves.
- `python3 tests/structure.py`: passes. `class_excess_loc` 16140 to 15966, `max_class_loc` 7279 to 7105, `module_excess_loc` 21259 to 20936, recorded in `tests/structure_budgets.json`. `coordinator_multiassigned_attrs` 98 at both ends: the moved functions wrote no attribute.
- `python3 tools/audit/classes/p2_fact_twice.py`: every `RESULT` line equal at both ends.
- The scoped gate, `GATE_SCOPE=auto GATE_SCOPE_BASE=324ee832 GOLDEN_MODE=drift GOLDEN_REF=324ee832 ./tests/run.sh`, split by the plan of `tools/ci/shards.py plan` into its fast shards and `RUN_PART=arch`: MODE SCOPED, 40 scripts to run, 4 scoped out, and each of the 40 exits 0 in its last run. Shards 3, 4 and the arch part ran at `18b84ea4ee`, the merge; shard 2 ran at this head. Shard 1 failed at the merge on `tests/entities.py` alone (`## Red checks`); that script passes at this head, 3312 of 3312, and so does `tests/features_plan.py`, 392 of 392, the one suite whose text changed after the merge. Shard 2 failed on `tests/stress.py` alone, one solve-time check of 136 (`light_new/winter` at a median 56.4x of its reference against 55.0x) while `tests/features_plan.py` ran beside it on the same machine; run alone at this head it passes, 136 of 136, and this patch touches no solver code.
- `python3 tools/pr/ci_predict.py --base 324ee832`: no red predicted, three unpinned sites (`## Unpinned sites`).

`tests/features_plan.py`'s new section names two plan-seam modules, and `dev/audit/harnesses/features_freeze.py` lists `published_plan` in the plan seam beside `plan_slots`; `features_freeze.py --check` holds. `tests/features.py` is 106172 lines, from a cap of 106187, and the cap is lowered to it.

The 22 killed-by records of the moved lines moved with them, re-anchored by `anchor_sites` of `tests/mutation_table.py`. Two records of `_build_data_dict` lines that no longer exist are deleted.

`tests/closures.json` gains the module in the 33 closures that hold `plan_slots.py`, which `coordinator.py` imported the same way. They were added by that rule and not measured by a trace here; CI's closures lane measures them.

## Unpinned sites

- `custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF` (`if TYPE_CHECKING:`): equivalent, since the name is false in every run.
- `custom_components/heatpump_optimizer/published_plan.py:310 RETURN_DEL` and `custom_components/heatpump_optimizer/coordinator.py:7730 GUARD_OFF`: killed by `tests/features_plan.py`, left to `mutation-autofix` to record.

The 69 below are not of this patch: `tools/pr/ci_predict.py --base 324ee832` lists none of them, and a diff against main shows them while the batch is unmerged. Their own pull requests answer them, and `mutation-autofix` pins the killed ones.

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

What this patch can say of them is what it ran itself: the scoped gate (`## Figures`), and `tools/pr/ci_predict.py --base 324ee832` predicts no red. The cheaper detector for all of them is that pair, run before a handoff. `tests / mutation` will be red here until `mutation-autofix` pins the killed sites under `## Unpinned sites`.

Two reds of the local gate were this patch's own, and were repaired before this handoff. A third, the timing check named under `## Figures`, came from a second suite on the same machine:

- `tests/arch_score.py`: red-team case 20b was first anchored on `_stored_isoformat`, which the pinned tree the case is applied to does not hold. The cheaper detector is that script itself; running the one case on a `git archive` of the pin takes a second.
- `tests/entities.py`: the new section's home was the model seam, since it imported two model modules and `features_freeze.py` did not list `published_plan`; and `tests/features.py` had fallen under its frozen line cap. The cheaper detector exists: `python3 dev/audit/harnesses/features_freeze.py --check` names the seam in a second.

## Approval

This patch changes no policy file. `dev/governance/dimensions/D15.md` is in a diff against main only through the batch (`56c597df98`, R12-HARN-D15-REPLAY), and its approval belongs to that pull request. None is claimed here.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
