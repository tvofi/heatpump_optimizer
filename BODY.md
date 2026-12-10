R11-D12-BUFFER-LABEL-P2: Carry 0 (item 0240ce36, from r11-d12-card-buffer-label) and Carry 1 (item c983b727, from #4104) are re-measured at the merge base and built here.

Re-measured at 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (origin/main). The three sites the carries name already apply the `buffer.is_store` rule on main:
- `render_text_summary`'s tank line (`topology.py`) reads "System water" where `buf["is_store"]` is false (3208b3ea01).
- The card's `placeLabel` returns `setup.box_system_water` for `buffer_tank` where `topo.buffer.is_store === false` (3208b3ea01).
- The buffer-temperature slot label is "System water temperature" through `_slot_labels` where `p.buffer_is_store` is false (8c4dd0a2cb).

A fourth publisher was still open: the sensor advisor (`topology.rank_sensor_advisor`, published as `sensor_advisor` and drawn by the card's advisor block from `row.label`). It built its labels from `_SLOTS` directly, bypassing `_slot_labels`. So the buffer probe read "Buffer tank temperature" where the buffer is not a store, and a radiator lower floor's return probe read "Floor loop return", while the setup diagram's slot named both by role. Now `_slot_labels` returns every slot's title, seeded from `_SLOTS` with the two role overrides on top, and `rank_sensor_advisor` translates that table. `describe_setup` is unchanged.

Alternatives considered:
- Re-apply the two role overrides inside `rank_sensor_advisor`. Rejected: that would make a second copy of the rule, which a later override would miss (fixer.md step 17, one owner per concern).
- Route `rank_sensor_gaps` through `_slot_labels` too. Not taken: its rows (`house_power_entity`, `outdoor_temp_entity`, `dhw_temp_entity`) name no slot either override touches, and it runs on sensor reads, where building `ThermalParameters` per call is added work. The census below drives its rows too and refuses the day they disagree with the diagram.
- A first cut renamed the helper and moved translation into it. Reverted, because it left two equivalent mutants (`_tr` over already-translated text, and an unused loop-variable rename). The final diff adds 3 production lines and changes 3.

## Head

`83557f359425986a92ea7d48363cc8d95b8a3b2a` merges origin/main `513331e0b9f0bf7a4113aa37904115286b43f188` into this PR's previous head `e3de48dbb6f935af03d0aac83221639ded62b8ee` (2026-12-10T19:56Z). Resolution: the claimnotes driver refused `tests/golden/claimed_drift.txt` with CONFLICTING CLAIMS on `coord_all_features`. Main's v10.3.0 stamp (5b73022563) emptied the claim list and set `claims-for: 10.3.0`; this branch's five `sensor_advisor` label claims are restated under it, and `R11-OWNER-FLOW-METER-HEAT-P2`'s `config_flow` claim, which that stamp released, is dropped. `claims-for:` equals VERSION 10.3.0. `tests/features_surface.py` auto-merged; no other file conflicted, and the production diff (`git diff origin/main...HEAD -- custom_components/`) is unchanged.

Earlier heads: e3de48db merged origin/main cb2072352a; 8f57676c merged 6ece58f66e (same claim conflict, against main's #4067 wood line). The figures below are stamped with the head and base they were taken at; those under "Re-taken at 83557f35" describe this head.

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`, which runs the census `slot names: the advisor and gap rows name each slot as the diagram does (72 rows)`. Command: `python3 tools/audit/seat/mutant_run.py --probe --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab...HEAD --spec <spec> --cmd 'python3 tests/features_surface.py'`. Each mutant printed `PROOF <name>: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`:
- `advisor_revert`: the fix's own revert. `rank_sensor_advisor`'s two added lines are replaced by the base's `_SLOTS` comprehension. The census fails on `('advisor', 'buffer_tank_temp_entity', 'Buffer tank temperature', ...)` and on the floor-loop return rows.
- `seed_revert_595`: `_slot_labels` seeded with `{}` again.
- `buffer_role_off`: `if not p.buffer_is_store:` becomes `if False:`.
- `radiator_role_off`: the radiator comparison is made unreachable.

`buffer_role_off` and `radiator_role_off` print the advisory `rule C` (the mutant edits a base line, not an added one). Those two gates are base lines this diff keeps, and the census now pins them through the advisor too.

`mutant_run.py --probe --diff ... --mutant 'custom_components/heatpump_optimizer/topology.py:595 LINE_REVERT' --cmd 'python3 tests/features_surface.py'` printed `PROOF custom_components/heatpump_optimizer/topology.py:595 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. `vacuous_probe.py --spec-out` drew exactly that one line revert at this diff; it is the `seed_revert_595` line, and it is measured.

Census precondition, shown to detect. The AST scan of `topology.py` for functions reading a slot title out of `_SLOTS` returns `['describe_setup', 'rank_sensor_advisor', 'rank_sensor_gaps']` at the base, so the check fails there. At the head it returns `['_slot_labels', 'describe_setup', 'rank_sensor_gaps']`, so it passes.

## Null control

- An install whose buffer is a store and whose lower answer is not radiators: every advisor label is unchanged. The census rows with volume 750 L and a manual valve, at any zone count, with no radiator answer, read the `_SLOTS` titles byte-for-byte (they are in the 72 rows and pass). `describe_setup` is untouched by the diff, so the setup diagram, its text summary and the `setup_topology` attribute cannot move.
- Goldens: `GOLDEN_MODE=drift`, `python3 tests/env_drift.py --all 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab` moved exactly 5 fixtures, 2 leaves each: `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_two_zone`. Each moved leaf is `sensors.{space,dhw}_heating_plan.extra_state_attributes.sensor_advisor.candidates[i].label`, going from 'Buffer tank temperature' to 'System water temperature'; those installs run no buffer store. Every other fixture printed byte-identical or `may-drift ... did not move here`. The five are claimed in `tests/golden/claimed_drift.txt`, with reasons rewritten from main's describe_setup claim to this leaf (rule 2: a list identical to the baseline's is refused).

D12 combination matrix. The label is a function of `p.buffer_is_store` and the lower-zone emitter answer only (`_slot_labels`'s two inputs), so the axes this change reaches are the ones that set them:
- buffer: store (750 L with a throttling valve) or not (20 L, or no valve);
- mixing valve: none or manual;
- zones: one or two;
- lower emitter: unset, floor or radiators;
- language: en, sv or de.

That is 2 × 2 × 2 × 3 × 3 = 72 installs, every one driven by the census, each comparing every advisor and gap row's label against the diagram's slot. The census asserts that both store answers and both floor-return answers were reached. The other D12 axes reach the label only through those two inputs:
- secondary heat, wood and the two-tank model move the buffer slot's place, not its title;
- DHW and the control surface do not reach it;
- cooling does not reach it;
- an optional sensor that is present is not a candidate. That is the existing null control `an already-configured sensor appears nowhere in the ranking` (tests/entities.py, #1269).

## Figures

- `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ok slot names: the advisor and gap rows name each slot as the diagram does (72 rows)` and `ok slot names: the functions reading a slot title from _SLOTS are the census's` at the head. Run against the base production tree (`advisor_revert` above), the 72-row check fails.
- Scoped gate: `python3 tests/closure.py select --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`. The first pass printed `MODE: SCOPED -- 30 script(s) run, 10 scoped out`, and every one named in `scope.run` was run at 8cc2d040c298, plus the `run_always` lines `closure.py selftest`, `layout.py` and `env_drift.py --claims-only`. All exited 0 except `golden.py` (run as `env_drift.py --all`: the 5 unclaimed drifts above, claimed at c6c8175e0d3c) and `guard_pins.py` (main's red, below). `stress.py` is left to CI's mutation check. At c6c8175e0d3c these were re-run with exit 0: `guard_pins.py`, `env_drift.py --all`, `entities.py`, `structure.py`, `features_surface.py` and `env_drift.py --claims-only`. `doc_claims.py` refused one census comment sentence over 40 words there (`long units 0 -> 1`); 9331654950f7 splits it, and there `doc_claims.py` printed `ALL 462 checks PASSED` and `features_surface.py` exited 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned sites against 84b68dc994c0).
- `python3 tools/audit/archscore/score.py --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`: `Architecture score: dS +0.0000 NULL`.

- Re-taken at 8f57676c on origin/main 6ece58f66e, 2026-12-10 UTC: `python3 tests/closure.py select --diff 6ece58f66ebfe19fca2fc3d76ff3616821c59c79` printed `MODE: SCOPED -- 30 script(s) run, 10 scoped out`. Run with `PYTHONPATH=tests/hastub`, each exit 0: `features_surface.py` (`ALL 637 FEATURE CHECKS (surface) PASSED`), `guard_pins.py` (`ALL 576 GUARD PIN CHECKS PASSED`), `entities.py` (`ALL 2940 ENTITY CHECKS PASSED`), `doc_claims.py` (`ALL 462 checks PASSED`), `features_plan.py` (`ALL 172 FEATURE CHECKS (PLAN SEAM) PASSED`), `env_drift.py --claims-only` (`claims hygiene: origin/main ok`), `env_drift.py` (`NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 5 committed fixture(s)`), `structure.py` (`STRUCTURE RATCHET PASSED`), `mutation_table.py --pin-killed --base origin/main` (`PIN KILLED: nothing to pin`, 0 new unpinned sites against 6ece58f66e), and `vacuous_probe.py --base $(git merge-base origin/main HEAD)` (`VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`).

- Re-taken at 83557f35 on origin/main 513331e0b9, 2026-12-10T19:56Z: `python3 tests/closure.py select --diff 513331e0b9` printed `MODE: SCOPED -- 31 script(s) run, 10 scoped out`. Run with `PYTHONPATH=tests/hastub`, each exit 0: `features_surface.py` (`ALL 638 FEATURE CHECKS (surface) PASSED`), `features_plan.py` (`ALL 201 FEATURE CHECKS (PLAN SEAM) PASSED`), `doc_claims.py` (`ALL 462 checks PASSED`), `structure.py` (`STRUCTURE RATCHET PASSED`), `env_drift.py --claims-only` (`claims hygiene: origin/main ok`), `GOLDEN_MODE=drift GOLDEN_REF=origin/main golden.py` (`NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`), and `mutation_table.py --pin-killed --base origin/main` (`PIN KILLED: nothing to pin`). The rest of `scope.run` is left to CI. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at 83557f35 exited 0, its CI PREDICT printing `no closures, fast, governance or instrument red predicted against 513331e0b9`; `tests/closures.json` at 83557f35 still lists `tools/audit/seat/verify_eight.py` under `inert_reads['tests/entities.py']` (main 4c658176d0), so the `tests / closures` red below is main's and no closure file is changed. `vacuous_probe.py --base 513331e0b9` printed `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `gate`: red at 70bdaf37ccf89a153d925a4626e5e48813153e7e (job 149023202888 printed `FAIL run(s) [48472039302] at this head are still being judged; their gate decides`). The head was `DIRTY` against origin/main 6ece58f66e, because GitHub's driverless merge cannot resolve the `tests/golden/claimed_drift.txt` claim conflict. 8f57676c resolves it with the claimnotes driver. Cheaper detector: `git merge-tree --write-tree origin/main HEAD`, which the merge train already runs and which dispatched this repair; no new detector is owed. Carry: dismissed: resolved by this merge.
- `tests / nightly-status`: red at 70bdaf37, and not in `merge_train.py owed-reds`, so it is not owed an answer.
- `tests / closures` and `tests / closures-autofix`: red in run 48547059725. closures printed `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`; the autofix printed `skip-merge-failed -- THE REPAIR DID NOT HAPPEN`. The read is already recorded: `tests/closures.json` at this head lists `tools/audit/seat/verify_eight.py` under `inert_reads` for `tests/entities.py` (main 4c658176d0, `ci_predict --apply-inert`), and this diff touches neither file. CI-of-record for this head is the ciproxy run (owner ruling 12-10 11:05Z): ref `ciproxy/4211-e3de48db` RESULT.md, head=e3de48dbb6f935af03d0aac83221639ded62b8ee merged with main cb2072352a, `run.sh rc=0 MODE: SCOPED -- 31 script(s) run`, selftests FULL 135 steps 0 failed, structure rc=0, `VERDICT: PASS`. Cheaper detector: `ci_predict --apply-inert`, which already recorded it on main; standing cost none.
- `pr-contract / pr-contract`: its run refused the body for not naming `tests / closures` and `governance / env-matrix`. closures is answered above; env-matrix is green at this head. This body answers it, with no code change owed (CI-of-record `ciproxy/4211-e3de48db` PASS).

## Forward-carry

- `tests/guard_pins.py`'s `_topology_pins` raised `KeyError: 'Buffer tank: 35 L'` at origin/main 84b68dc994c0 (main's `tests / fast (3.14, 4/4)` red, recorded in #4130's body). The pin reads the one-zone summary of a 35 L buffer, which 3208b3ea01 heads "System water: 35 L" under this group's `is_store` rule. Main now carries the same re-key (4ba86c8060), so the merged diff no longer touches `guard_pins.py`. Cheaper detector: `guard_pins.py` is in `topology.py`'s measured closure, so the scoped gate selected it for 3208b3ea01; a local scoped run before that handoff would have caught it. No new detector is owed. Carry: dismissed: built in this pull request.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



