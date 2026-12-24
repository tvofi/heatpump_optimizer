Batch B of round 12: seven reviewed changes, merged one after the other on batch A (`324ee832aae81a54ce0133ea46cbb16ec9301b94`, `handoff/r12-batch-a`), which merges first. Until it does, the diff against main carries batch A too.

Closes #4463
Closes #4465
Closes #4504
Closes #4498
Closes #4506
Closes #4469
Closes #4672
Closes #4673
Closes #4676
Closes #4683
Closes #4684
Closes #4685
Closes #4577
Closes #4653
Closes #4663
Closes #4659
Closes #4692
Closes #4665
Closes #4439
Closes #4725
Closes #4489
Closes #4502
Closes #4533

Refs #4677: `D7-k1-28` and `D7-k1-29` are fixed here; `D7-k1-17` is not.
Refs #4731: the class roll-up; its members stay open.

## What it holds

Each item was reviewed at the sha in the second column. Its own body has the behaviour per finding, the proofs and the figures.

| item | reviewed sha | merged by | its body | its verdict | in one line |
|---|---|---|---|---|---|
| R12-SEAM-services-repairs-F | `307e469a09beaac736c71c52c8321c0d6a01cccf` | `df0b99e500b7` | `handoff-body/r12-fix-services-repairs-f-r3` | `probe/pre-services-repairs-f-307e469a-local` | what the services and the repair notices say is what happened |
| #4910, R12-NZONE-SCHEMA | `875864e07b5c0677edc5093e63c0974261220ee1` | `038f792835a4` | #4910 | `probe/pre-4910-875864e0-local` | the zone-group schema; no form writes it and no model reads it yet |
| #4858, R12-SEAM-structure-counters | `2395affaddb8cf5e0e42aa5e6b2df4327cdc23f1` | `05ca869d8fbb` | #4858 | `probe/pre-4858-2395affa-local` | `tests/structure.py` counts every spelling its docstrings claim |
| #4809, R12-SEAM-money-tariff | `f51da01d7341e4b34f786e310b3f320f4aa41e08` | `508aca708b88` | #4809 | `probe/pre-4809-f51da01d-local` | money, tariff and capacity-limit pricing |
| #4912, R12-TEXT-act-wrong-first | `2e6ed20c19aa975a11d6fae6629a05d16b5db677` | `f563ce82d077` | #4912 | `probe/pre-4912-2e6ed20c-local` | twelve texts that made a user act on a wrong fact |
| R12-SEAM-config-validation | `0c5a4ee27ab647b8ab31831a256f8254026ff918` | `35b38ff0c0ae` | `handoff-body/r12-fix-config-validation-p4` | `probe/pre-config-validation-p4-0c5a4ee2-local` | what a flow takes is judged before it is stored |
| R12-MOVE-M2-SOLVE-PIPELINE part P2 | `274e7467c4f6aadbfc99977efcae0aebb680da4c` | `d35e97733792` | `handoff-body/r12-fix-m2-p2` | `probe/pre-m2-p2-274e7467-local` | the fuse guard in the scheduled solve is pinned; tests only |

#4910, #4858, #4809 and #4912 are open pull requests; their changes land here.

### Resolved by hand

| merge | file | taken |
|---|---|---|
| services-repairs-F | `coordinator.py`, the efficiency-drop notice | their notice call with the entry, and batch A's separate text for a month without a cost |
| services-repairs-F | `coordinator.py`, `_freq_watchdog` | their notice call with the entry; the learning gate keeps the hot-water split |
| services-repairs-F | `tests/features.py`, the refused undo | their key for the refusal, batch A's wording |
| services-repairs-F, #4910, #4912 | `tests/features_surface.py`, `tests/features_inputs.py` | both sides added a section at the same place; every section stays |
| #4910 | `entry_config.py`, the reset's list | the zone groups are added; the two entity lists stay out, because a reset already keeps them by the type they are read as |
| #4910 | `store.py`, `tests/features.py` | batch A's sensor domains and every `zone_loss_*` domain; both names in the test's list |
| #4809 | `coordinator.py`, the learned capacity limit | see below |
| config-validation | `coordinator.py` | `_entity_price` is gone, since nothing reads it; `_audit_price_units` keeps its entry |
| config-validation | `services.py`, `assign_entity` | both checks: a shared entity is refused first, then every entry is judged before one is written |
| config-validation | `tests/entities.py`, `tests/features.py` | both sides' names |
| #4809, config-validation | `tests/features_frozen_budgets.json` | the merged script's own line count |

**The learned capacity limit.** Two changes met here. Batch A reads a sample at the outlet the pump charged the buffer at (D2-s2-02). #4809 holds a sample at its bucket's floor temperature (#4653). The merged rule does both: a sample is divided by the COP at the outlet it was delivered at and multiplied by the COP at the bucket's floor, and the limit divides by that same floor COP. So today's buffer temperature moves no limit, and a direct plant reads as before.

### Added beside the merges

- `quiet_windows.py` imports `silent_mode` at module level instead of inside two functions. #4858's rule reads a symbol that only a function imports as dead, and `silent_mode.level_floor_kw` was one. `silent_mode` does not import `quiet_windows`, so there is no cycle.
- `tests/seam_map.json` names the seam of `coordinator._store_admitted`, a helper from batch A. `tests/structure.py` refused the batch without it at `f563ce82d077ddf867d221d1406d098d21ba4d0b`, while batch A passes alone.
- `tests/mutation_ledger`: three rows are re-keyed to the reworded line in `quiet_windows.py`, and the triage of a floor that #4809 removes is deleted.

## Head

f452357c7f3f660bd2367f16ba45f03e7cc067bb

It holds the live head of #4910, `e8f3eaaaa924baabfdfc2c4da9e7946e4a8704b5`, whose pins were already in the tree. The verdict on the combination is `probe/pre-batch-b-f452357c-local`.

Base: batch A, `324ee832aae81a54ce0133ea46cbb16ec9301b94`; main under both is `b3809bfe1ab79c8c7047722d811c40d2c723494a`.

## Mutation proof

Each item's proof is in its own body, taken at the head that body names. New here is the merged capacity rule:

- In `_fold_capacity_envelope`, the sample's COP read at the buffer's own temperature instead of the charging outlet: the D2-s2-02 check in `tests/features_model.py` fails. A healthy pump behind a throttling valve then reads 9.03 % short of its rating. Unmutated, the two sections pass, 35 of 35.

## Null control

In the same run a direct plant, which has no throttling valve, reads 0 % short with and without that mutation, and a pump delivering 60 % is still limited 40 % down. The review's own probe reads no limit for a healthy pump and 0.800 of the maximum for one delivering 80 %, in 16 of 16 cases each.

## Figures

Read on the joined tree unless a line names another. 2026-12-24.

- `tests/structure.py`, on `8cb205e9d2838f1702531592b696d78d9c56f144` merged with main `5d92b1e54c87464e1f6ac99a71db15af14b6568a`: passed. Only `tests/mutation_ledger` changes between that commit and this head.
- Its rows here, with main `b3809bfe` in brackets: `class_excess_loc` 16040 (16181), `max_class_loc` 7212 (7316), `module_excess_loc` 21169 (21328), `seam_cut_total` 408 (409), `in_function_copies` 4 (6). No row that main has rises, and none is above batch A's.
- #4858's three new rows: `dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 891. #4858 alone reads 882; config-validation adds 3 lines to a base of the config flow and 6 to the bases of the options flow.
- `tests/closure.py no-copies`: passed at `d35e97733792fb94f374fb36f8a829c26afc9ed4`, whose test and production files are this head's.
- The rows of `tests/mutation_ledger`, 10166 at `599b556b65b6288f046449e47ba006a950a4f39b`: each names a line its file still holds.
- `tests/features_model.py`, the #4653 section and the learners-admission-F section alone: 35 of 35, on the tree of `508aca708b885eb1ad4dc4d57695427b0740cf7e`.
- On batch A with config-validation, `3acc44e40ae87dcbb7b083041f420f9654e61f73`, before the join: `tests/config_flow_steps.py` 1173 of 1173, `tests/features_actuation.py` 281 of 281, `tests/guard_pins.py` 636 of 636, `tests/class_ratchet.py` passed.
- Review probe of the capacity limit at this head: 192 of 192 cases right (`probe/pre-batch-b-f452357c-local`).
- Not run here on the joined head, and left to the cloud's whole test: every other test script, `tests/entities.py`, `tests/config_flow_steps.py` and `tests/features_plan.py` among them.

## Unpinned sites

Not enumerated on the joined head. The sites the items add are listed with the script that kills each in the bodies of services-repairs-F and config-validation, and batch A's in its own body; `mutation-autofix` pins what still has no row. #4910's pins, `e8f3eaaaa924baabfdfc2c4da9e7946e4a8704b5`, are in this head.

## Architecture score

- coord_footprint: not read on the joined head. The last reading, on the stack below config-validation at `c7e4273578ee`, was 2512 against main's 2509: the merged stack raised it to 2515, for the reasons in its own pull requests, and config-validation took 3 off.

## Red checks

- `tests / mutation`: red by construction on the sites under `## Unpinned sites` until `mutation-autofix` pins them. The cheaper detector is `tools/pr/ci_predict.py`; it exists.

Reds on earlier commits of the items are answered in each item's own body.

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to a later group, so this diff corrects only the main-fuse sentences there. That group's brief needs this list. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses the destination, R12-TEXT-docs-mechanics; the list is reported to the orchestrator for that group's brief
- This group's own brief words fact 6 as "at the next plan step". The code writes at a step only where the plan changes, so the brief needs the wording of row 6. Carry: dismissed: built here, only the brief's own sentence is left, and it is reported to the orchestrator

## Friction

- The merge driver adds both sides' reductions in `tests/structure_budgets.json`. Where two changes shorten the same lines the sum is too low, and `--record` then refuses the measured value as a loosening. Here the rows were recorded from batch A's file instead, which none of them exceeds.

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for the code-owned files that batch A and #4909 bring into the diff against main. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
