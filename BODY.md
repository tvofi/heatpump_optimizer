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

## Merge

`073e24c876a6cd383837aa4ab96e2dd400a59397` merges origin/main `1664b55c46` (after the v10.2.6 stamp, #4207 and #4210) into the head `421a03bccb`. Two files conflicted; no production file was touched by the resolution.
- `tests/golden/claimed_drift.txt`: the `claimnotes` driver refused `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal` and `coord_two_zone` (CONFLICTING CLAIMS: the v10.2.6 stamp emptied the R11-SEAM-product-text slot-label claims that this branch had rewritten). Resolved by `claim-files.md`: kept this branch's five `sensor_advisor candidates[*].label` claims, which its own `topology.py` diff still needs, under main's `claims-for: 10.2.6` (= `VERSION`), and replaced the stamped R11-SEAM-product-text paragraph with one describing this branch's claim. No golden fixture was re-recorded.
- `tests/guard_pins.py`: took main's #4210 `tank_rows` pin, which supersedes this branch's one-line re-key of the same "System water" heading and adds the store/non-store arm.

## Head

`073e24c876a6cd383837aa4ab96e2dd400a59397` is the head measured: the merge of origin/main `1664b55c46` into `421a03bccb` described under `## Merge`; the figures in `## Figures` naming it were taken there, the rest describe the earlier heads named below.

`421a03bccb685180780c86040ea3c579371af271` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4211.md`. The authored code head is `9331654950f7ce792c6fbc44f552022f5ad0acae`.

`7c33b54e1f66e3332011ab9aa985937feaf8bc7a` merges origin/main `44bcd60824` into the authored code head `9331654950f7ce792c6fbc44f552022f5ad0acae` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

9331654950f7ce792c6fbc44f552022f5ad0acae, measured on 2026-12-09 UTC, on base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (origin/main at the fork). origin/main moved to 44bcd60824 before the handoff; `git merge-tree --write-tree origin/main HEAD` reports no conflict, and no figure above was re-taken on it.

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

- Merge `073e24c876a6cd383837aa4ab96e2dd400a59397` (origin/main `1664b55c46`, 2026-12-10 03:54 UTC): `python3 tests/env_drift.py` printed `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes` (exit 0). With `PYTHONPATH=tests/hastub`, `tests/structure.py`, `tests/guard_pins.py`, `tests/entities.py`, `tests/features_surface.py` and `tests/doc_claims.py` exited 0, and `GOLDEN_MODE=drift python3 tests/golden.py` exited 0. Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 30 script(s) run, 10 scoped out`; the rest of `scope.run` is left to CI.
- `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ok slot names: the advisor and gap rows name each slot as the diagram does (72 rows)` and `ok slot names: the functions reading a slot title from _SLOTS are the census's` at the head. Run against the base production tree (`advisor_revert` above), the 72-row check fails.
- Scoped gate: `python3 tests/closure.py select --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`. The first pass printed `MODE: SCOPED -- 30 script(s) run, 10 scoped out`, and every one named in `scope.run` was run at 8cc2d040c298, plus the `run_always` lines `closure.py selftest`, `layout.py` and `env_drift.py --claims-only`. All exited 0 except `golden.py` (run as `env_drift.py --all`: the 5 unclaimed drifts above, claimed at c6c8175e0d3c) and `guard_pins.py` (main's red, below). `stress.py` is left to CI's mutation check. At c6c8175e0d3c these were re-run with exit 0: `guard_pins.py`, `env_drift.py --all`, `entities.py`, `structure.py`, `features_surface.py` and `env_drift.py --claims-only`. `doc_claims.py` refused one census comment sentence over 40 words there (`long units 0 -> 1`); 9331654950f7 splits it, and there `doc_claims.py` printed `ALL 462 checks PASSED` and `features_surface.py` exited 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned sites against 84b68dc994c0).
- `python3 tools/audit/archscore/score.py --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`: `Architecture score: dS +0.0000 NULL`.

## Red checks

At 421a03bccb (answered here; not repaired by the merge):

- `governance / instrument-self-tests`: red on main's own D5 scope cap (`FAIL SCOPES null`, `FAIL D1`/`FAIL D2` mode=cells, `check_scopes` over `ledger.max_units`), the same three lines #4203 and #4210 show; the hotfix #4209 cures it. This change does not reach `dev/audit/config/scopes.json`. It is an instrument self-test red that blocks no merge by owner ruling 12-09.
- `tests / nightly-status`: red on main's nightly, outside `merge_train.py owed-reds`; not answered.
- `gate`: failed only on the interlock line `FAIL run(s) [48439220286] at this head are still being judged; their gate decides`, which names the run carrying the two reds above; no check of its own.

## Forward-carry

- `tests/guard_pins.py`'s `_topology_pins` raised `KeyError: 'Buffer tank: 35 L'` at origin/main 84b68dc994c0 (main's `tests / fast (3.14, 4/4)` red, recorded in #4130's body). The pin reads the one-zone summary of a 35 L buffer, which 3208b3ea01 heads "System water: 35 L" under this group's `is_store` rule. It was re-keyed here; the merge of `1664b55c46` takes main's #4210 pin in its place, and `guard_pins.py` exits 0 at the merge head. Cheaper detector: `guard_pins.py` is in `topology.py`'s measured closure, so the scoped gate selected it for 3208b3ea01; a local scoped run before that handoff would have caught it. No new detector is owed. Carry: dismissed: built in this pull request.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`


