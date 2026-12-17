Fix review: blocked 64bd3ba2a5549749337897de93e2470044f9bdd3 mutation-vacuous: topology.py _SLOTS house_supply_temp_entity place upper_zone->mixing_valve and flow_meter_entity device_class _FLOW->None survive entities, features_surface and card

bus-nonce: cb40672965536dca8d61a68d8e749c8e
pending-ci: tests / coverage

## Block

Round 1 of this head: a full review against merge base 870a610b. The block is on tests. Two hand mutants on lines this PR adds to `custom_components/heatpump_optimizer/topology.py` `_SLOTS` survive every scoped killer: `tests/entities.py` (ALL 3120 ENTITY CHECKS PASSED), `tests/features_surface.py` (ALL 768 FEATURE CHECKS (surface) PASSED) and `node tests/card.mjs` after `tests/plan_view.py` (ALL CARD CHECKS PASSED). Each was run in a detached worktree at this head. The diffs and outputs are in `ev/mutant-m7.txt`, `ev/mutant-m5.txt` and `ev/card-survivors.txt`.

- m7: the `CONF_HOUSE_SUPPLY_TEMP_ENTITY` row's place `"upper_zone"` changed to `"mixing_valve"`.
  - The body's Places bullet and the row's own comment state the reason for that homing: "Homed in the house box, the one place every layout draws, rather than on the valve, which a direct-fed house does not have."
  - Under the mutant, every D12 cell with mixing valve `none` silently stops publishing the house-circuit supply slot. That is 64 of the 256 cells.
  - The D12 test ("the added slots follow their places over all 256 D12 cells") does not catch it. Its `_want` reads `_place` from `topology._SLOTS` itself, so the check is self-referential for placement. It proves that a slot follows whatever place the table names. It does not prove that the house-circuit slots are drawn on every layout.
  - The reached row "mixing valve none x house-circuit flow/supply/return slots present" is therefore enumerated but untested.
  - A killing check would fix the expected place, or the expected presence per cell, independently of `_SLOTS` for the added keys. An example is a literal expected-place map for `_ADDED_SLOT_KEYS`, or an assertion that the three house-circuit slots and the space pump appear in every cell.
- m5: the `CONF_FLOW_METER_ENTITY` row's device class `_FLOW` changed to `None`.
  - The device class is what the card's picker ranks candidate entities by.
  - The pre-existing slots carry per-key probe checks ("house_power_entity asks for a power probe"). None of the eleven added rows has an equivalent check of its device class: the D12 arm compares `entity`, `domains` and `place` only.
  - A killing check would assert each added slot's `device_class` against a literal: the loop flows `volume_flow_rate`, the temperatures `temperature`, heat output `power`, and duty and relays none.

Both lines are pure additions, so `mutant_run.py --list` draws no `LINE_REVERT` on them and the vacuous probe's PASS (rule A 0, B 0, C 0, 11 line reverts) does not reach them. The body says as much ("they are mutated by hand"). Its hand set H2 to H6 did not mutate a place or a device class.

## Findings

None beyond the block.

## Evidence

- Head: `64bd3ba2a5549749337897de93e2470044f9bdd3`, the PR's live head read by `gh api` (`ev/HEAD.txt`). Merge base 870a610b01925eacfc0f9cba97b60791ba08c83c. `git merge-tree --write-tree origin/main HEAD` exits 0, so it merges cleanly with main at 173db735.
- Role contract: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Mutants killed:
  - m1, `_slot_driven` -> `return True`: `tests/entities.py` 1 of 3120 FAILED on "the added slots follow their places over all 256 D12 cells" (`mixing_valve_write_entity shown=True want=False`). This confirms the body's H6.
  - m8, smart-write gate `== MODE_SMART_WRITE` -> `!= MODE_NONE`: killed by the same check.
  - m3, VVC pump row `dhw_tank` -> `heat_pump`: killed only by the census precondition "the D12 cells reach every place an added slot is homed at, and its absence". That check is incidental: it fires because no added slot is left at `dhw_tank`.
  - m6, `_SV` "Heat output" deleted: `tests/features_surface.py` 1 of 768 FAILED ("every D12 setup row reads the same plant in every language").
  - Killing lines: `ev/killing-lines.txt`.
- Unmutated head:
  - `features_surface.py` rc=0 and `card.mjs` rc=0 (`ev/base-*.tail.txt`).
  - `tests/structure.py`: STRUCTURE RATCHET PASSED.
  - `tests/env_drift.py --claims-only`: ok.
  - `env_drift.py --all` and `GOLDEN_MODE=drift tests/golden.py`: NO UNCLAIMED DRIFT: 57 and NO STALE FIXTURE: 57. This agrees with the body's six claimed coord fixtures (`ev/env_drift-all.tail.txt`).
  - `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: ALL 112 HARNESS HEADER CHECKS PASSED.
  - `_SLOTS`: 32 at the head and 21 at the base. `POSITION_PLACES` is the same nine places at both ends.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`.
- Kernels:
  - `cloud-setup.sh --kernels python3 tests/features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels-features-surface.txt`).
  - `--kernels python3 tests/entities.py` did not complete here: memory pressure from concurrent mutant runs, then stopped. Its tail is in `ev/kernels-entities.tail.txt`.
  - The body's per-kernel entities runs and cloud CI's PASS stand for that sweep. I did not re-derive them.
- The VERSION, manifest version and RELEASE_NOTES heading diff is empty.
- `hybrid_source.configured(config)` is `bool(config.get(CONF_HYBRID_SOURCE_ENABLED))`, so the hybrid-summary move is behaviour-identical. `setup_summary` is the moved body verbatim.
- CI:
  - `merge_train.py classify 64bd3ba2... --pr 4321` read `WAIT ... pending: gate red: none` from 08:56 to the last run, with no change, more than 60 minutes (`ev/classify.log`).
  - Live check-runs: `tests / coverage` is in progress. `tests / nightly-status` is a failure, but it is not in `merge_train.py owed-reds` (coverage-ratchet, fast, mutation, typing, validate-hacs), so it is not owed.
  - `governance / instrument-self-tests` has concluded and is no longer listed as unfinished or failed.
  - Cloud CI ref `ciproxy/4321-64bd3ba2` RESULT.md: VERDICT: PASS at this head.
- Figures not re-derived:
  - The body's per-kernel entities counts (the sweep was cut short here).
  - The 948 s pin-killed baseline.
  - "17 of the 21 earlier slots" in Forward-carry.
- D12 matrix: the body's 256-cell product over zones, hot water, valve mode, wood furnace, buffer, lower emitter and wood coil was read in `tests/entities.py`. The axes reached are enumerated. The placement assertion inside it is the m7 gap above.

- Head moved after measurement. Before the push, the PR's live head read `9b868630e7b1390d364bdfc12557d462dad74dcf`, which is `ci: merge main` on top of this head and brings in #4295, #4319 and #4323. `review_carry.py 64bd3ba2 9b868630` prints `FRESH-REVIEW`.
  - This verdict judges `64bd3ba2a5549749337897de93e2470044f9bdd3` only.
  - At 9b868630 both mutated `_SLOTS` lines are unchanged (topology.py:167-168 and :181-182).
  - The merge adds 62 lines to `tests/entities.py` and 404 to `tests/features_surface.py`. I did not re-run the m5 and m7 mutants against those added tests.
