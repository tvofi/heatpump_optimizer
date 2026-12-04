Fix review: merge f57fc854bb8d61f627fb82d4213da953c70ef446

bus-nonce: 136cb7819d1235478d79e2cce9af627e
pending-ci: gate

## Scope

Round 2. This is a delta review over the reviewed head 1818a7e6833e1ac65244e760c19ce1816e3da720. The delta is `git diff 1818a7e683 f57fc854bb`: 97c0d601df, 39c4843442 and 08b881593d, then the merge commit f57fc854bb. It touches six files: `strings.json`, the en, de and sv translations, `docs/configuration.md` and `tests/entities.py`. Each production change is a single string leaf, `dhw_combi_legionella_force`, which is display text and has no code path. It puts no other reviewed code at risk, so the scope is not widened.

## Evidence

- RESULT: The prior block is resolved. `options.step.building.sections.combi.data_description.dhw_combi_legionella_force` no longer states the drinking-water rule or the 60/50 °C values in `strings.json`, `en.json`, `de.json` or `sv.json`. Each now defers to local guidance and the installer: "local guidance … installer", "örtlichen Vorgaben … Installateur" and "lokala riktlinjer … installatör". The combi row in `docs/configuration.md` carries the same sentence.
- RESULT: The census now reads every config/options `data_description` key containing `legionella`, excluding prefill. `_legionella_help` iterates every key instead of the two fixed ones. My own walk of the four files at the head returns 13 keys per file, 4 of them prefill, which matches the body. `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head prints `ALL 2882 ENTITY CHECKS PASSED`, rc=0 (`ev/entities-head.txt`).
- RESULT: The prior block reproduces under the new test. Mutant `de-base` restores the base drinking-water-rule sentence in `de.json` only, in a fresh worktree at the head. `tests/entities.py` returns rc=1 with `1 of 2882 ENTITY CHECKS FAILED`: exactly `de.json: the legionella help texts state no health fact, rule or temperature, and the deciding ones defer to local guidance and the installer [options.step.building.sections.combi.dhw_combi_legionella_force]` (`ev/mut-de-base.txt`).
- RESULT: The null control passes. Mutant `null` makes an inert edit to the same `de.json` leaf, inserting "wirklich" and keeping the deferral. It returns rc=0 with `ALL 2882 ENTITY CHECKS PASSED` (`ev/mut-null.txt`).
- RESULT: An unclassified key fails. Mutant `sv-newkey` plants `dhw_combi_legionella_extra` in `sv.json`'s combi `data_description`. It returns rc=1 with `sv.json: every legionella help key is classified as deciding or timing [dhw_combi_legionella_extra]` red, beside the existing key-parity check (`ev/mut-sv-newkey.txt`).
- RESULT: The defer arm is live. Mutant `en-nodefer` drops the deferral sentence from `en.json`'s combi leaf. It returns rc=1, and the legionella check is red on that leaf (`ev/mut-en-nodefer.txt`).
- RESULT: The classification sets are load-bearing. Mutant `test-unclassify` removes `dhw_combi_legionella_force` from `_LEGIONELLA_DECIDING_KEYS`. It returns rc=1 with 8 checks red: for each file, the classified check and the "five deciding" check, which reads 4 (`ev/mut-test-unclassify.txt`).
- RESULT: Every mutant is my own and distinct from the fixer's set. Each ran as a single edit in a fresh worktree at the head.
- RESULT: Body figures I re-derived at the head match:
  - 13 legionella `data_description` keys per file, 4 of them prefill;
  - 5 deciding keys;
  - the marker probe has 28 inputs, 19 that must fire and 9 that must stay quiet;
  - `ALL 2882 ENTITY CHECKS PASSED`;
  - the prose grep (`git grep -n -i -E "bacteri|drinking-water rule|Trinkwasserregel|60 °C in large" -- README.md docs custom_components ':!docs/site/fonts'`) returns 1 line, `icons.json:217` `mdi:bacteria-outline`.
- RESULT: Some body figures I did not re-derive and cite from the body: the scope line `MODE: SCOPED -- 14 script(s) run`, the golden, doc_claims, closure-selftest and structure lines, and the fixer's own null control at 97c0d601df (`4 of 2881`).
- RESULT: The class is closed at its stated rule. The rule reads every legionella help key, and the remaining non-help legionella strings (issues, services, section names) were inside round 1's full-scope review and were not blocked. The delta does not touch them.
- RESULT: `git merge-tree --write-tree origin/main f57fc854bb8d61f627fb82d4213da953c70ef446` exits rc=0 with no conflict (`ev/merge-tree.txt`).
- RESULT: `git diff <mb>...origin/main -- dev/governance/roles/` is empty, so the contract is current. VERSION, the manifest and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT: Round 1's other RESULT lines carry, since the delta touches neither the notice nor the promise strings and their checks.
- RESULT: CI on this head: `merge_train.py classify f57fc854bb8d61f627fb82d4213da953c70ef446 --pr 4066` polled every ~72 s from 03:43Z to 04:14Z, and every run printed `WAIT f57fc854bb8d61f627fb82d4213da953c70ef446 pending: gate red: none` (`ev/classify.log`). No red was read, so no `## Red checks` answer is owed at this head. The verdict is returned with `pending-ci: gate` for the relay.

## Friction

- Out of scope: the session checkout had an untracked directory named `".git\n/"`, which I did not create. A Stop hook asked for it to be committed, and the brief forbids any push but the probe ref, so it was left uncommitted. Carry: dismissed: session environment, not this PR's code
