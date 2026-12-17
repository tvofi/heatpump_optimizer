Fix review: merge 13a46c7711caba329718fae83dbb98142b5d3c53

bus-nonce: ed80af598b3ae3aa04d3a8b2c7b6e93b

## Scope

Delta review (round 2 for this PR; owner ruling, later rounds review the delta only) of `git diff 64bd3ba2a5549749337897de93e2470044f9bdd3 13a46c7711caba329718fae83dbb98142b5d3c53`. The prior verdict (probe/rev-4321-cb406729) blocked as mutation-vacuous on two topology.py `_SLOTS` mutants. Nothing in the delta widened the review: its only branch-owned change is in tests/entities.py, and no `custom_components/` line moved.

## Evidence

- Delta composition: 47f2c8fd9a adds 44 lines to tests/entities.py, a literal place/device_class map (`_ADDED_SLOT_WANT`) checked through `topology.describe_setup` over the 256 D12 cells. 9b868630e7 is a main merge (2d8a4d093d). Its tree equals `git merge-tree --write-tree 64bd3ba 2d8a4d093d` (an empty `git diff --stat`), so it carries no hand resolution. 13a46c7711 merges 47f2c8fd9a into 9b868630e7, and its tree is identical to 47f2c8fd9a.
- RESULT: mutant m7 is killed. `_SLOTS` CONF_HOUSE_SUPPLY_TEMP_ENTITY place was changed from "upper_zone" to "mixing_valve" by hand. tests/entities.py then reports `FAIL each added slot sits at its literal place with its literal device class over all 256 D12 cells [.../house_supply_temp_entity []...]` (ev/m7_house_supply_place.txt, line 622).
- RESULT: mutant m5 is killed. `_SLOTS` CONF_FLOW_METER_ENTITY device_class was changed from `_FLOW` to `None` by hand. The same check then reports FAIL `[flow_meter_entity [('heat_pump', None)]...]` (ev/m5_flow_meter_class.txt, line 622).
- RESULT: null control. At the unmutated head the same check reads `ok` (ev/m0_unmutated.txt, line 622). The other FAIL lines (a3/a4/a5/a10 families) appear identically in all three runs, so they are the suite's negative-control self-test output and not caused by the mutants. ev/check622.txt has the three lines side by side.
- The runs used `PYTHONPATH=tests/hastub /opt/hpo/venv-ci/bin/python tests/entities.py` with OPENBLAS_CORETYPE=Haswell. Each was cut by a 220 s timeout (rc 124) after line 3198, well past the check at line 622. These are the timeout's exit codes, not the test's verdict. After the runs the worktree was restored and is clean (ev/wt_status_after.txt is empty).
- The `--kernels` sweep was not run. The delta writes no `custom_components/` line and its new check compares strings, not solver floats.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- Merge with main: `git merge-tree --write-tree origin/main 13a46c77` exits 0 with `MERGE-CLAIM: resolved tests/golden/claimed_drift.txt` plus two LEDGER-MERGE resolved lines, and no conflict.
- CI: `merge_train.py classify 13a46c77 --pr 4321` prints `GREEN 13a46c7711caba329718fae83dbb98142b5d3c53 pending: none red: none` with rc 0 (ev/classify.txt). Cloud CI ref ciproxy/4321-13a46c77 at this exact head reads `VERDICT: PASS`, `run.sh rc=0 MODE: SCOPED -- 33 script(s) run, 9 scoped out.` (ev/ciproxy_RESULT.md).
- No GitHub GraphQL was available, so review_packet.py rendered with `REFUSE head-ready ... classify unreadable (rc 2)`. The packet was still written. Live checks were re-read through classify, which uses REST, as quoted above.
- The delta touches no VERSION, manifest version or RELEASE_NOTES heading.
- The head is unchanged from the dispatch: 13a46c7711caba329718fae83dbb98142b5d3c53.

## Findings

None. Both prior findings are settled at this head.
