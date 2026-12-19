Fix review: merge 8b64b34436b4da0b0cd48b6dc2d5db9fd237be72

bus-nonce: d85f569244d21bb55e310826b203d1cc

## Findings
- Note: harness: the group has no finder's harness: the brief cites no issue (source `user`, `issues: []`), so the reviewer's evidence is the brief's own measurement, re-run at the merge base 82fd691f. Carry: dismissed: no finder harness exists for a user-sourced group; measurement re-run instead
- Note: the repair flow `issues/scenario_external_offer` also offers `scenario_entity`; `_steps_offering` reads only `config`/`options` steps and `_OPTION_FIELDS`, so the new check does not pin that surface. The body declares it and the flow belongs to the scenario-savings option, so the placement claim holds. Carry: dismissed: disclosed in the body, the surface agrees with the placement
- Note: `tests / nightly-status` is red at the head; it is outside `merge_train.py owed-reds`, and `classify --pr 4356` reads GREEN. Carry: dismissed: non-owed red, not introduced by a test-only diff

## Evidence
- Diff: `tests/entities.py` +70 and the PR's own delivery row only; no `custom_components/` change, VERSION/manifest/RELEASE_NOTES/goldens untouched; `git merge-tree --write-tree origin/main 8b64b344` clean (tree 7f6430da); roles diff since merge base empty.
- Carry 0 re-measured at 82fd691f: `git grep -nicE "valve.{0,40}(position|opening|percent|stroke)" -- custom_components/` = one hit, `mixing_valve.py:33` comment; null control `(target)` = 25 files, 278 lines; const CONF_*VALVE* = 6 keys, 0 position-named. Figures match the body (`ev/measure-part1-part2.txt`).
- Carry 1: `scenario_entity` in production appears only on the `scenario_savings` picker row, both flows' `scenario_savings` strings, repairs, scenario modules and the card's `health.input_scenario_entity` label; nothing in topology.py. Four new checks `ok` at head (`ev/entities-head.txt` lines 854-857).
- Mutants (reviewer's own, `ev/mutant-M*.txt`), each killed: M1 `_OPTION_FIELDS` scenario row step -> `grid_fees` reds "offered on the scenario-savings page only"; M2 `describe_setup` `present["buffer_tank"] = not config.get("scenario_entity")` reds "draws nothing over all 32 setups"; M3 `strings.json` options/grid_fees data gains `scenario_entity` reds the page check via the strings route. No check re-implements a production formula: they read strings.json, `_OPTION_FIELDS` and `describe_setup` output.
- CI: `merge_train.py classify ... --pr 4356` GREEN, pending none, red none; ciproxy/4356-8b64b344 RESULT `VERDICT: PASS` (run.sh SCOPED 3 scripts rc=0, structure rc=0); local `closure.py select` SCOPED 3 run, `structure.py` PASSED. Head: `ev/head.txt`.
