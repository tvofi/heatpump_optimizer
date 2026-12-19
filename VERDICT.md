Fix review: merge 86d835f9e962fd0744ae68e79615a72bddc40e78

bus-nonce: 9655cf7b7e9f1f929c7e3998abf32012

## Round

Second round on #4353. This is a delta review (tvofi 2026-11-09): `git diff 6c3f1ec28e186b19e551eb3c016ae1654053d12f 86d835f9e962fd0744ae68e79615a72bddc40e78`, limited to the PR's own files. The PR's own files are `git diff --name-only $(git merge-base origin/main HEAD) HEAD` at merge base f68df35fe70128e73dc88fa28f593d08fcc17a5c. The PR's own delta is commit c890799f90 (`topology.py` +30, `tests/features_surface.py` +7). 86d835f9 is a clean merge of main. The prior round's single block was `class-open: axis language unenumerated (e.g. de room_source_a_surface_entity label)` from probe/rev-4353-a654b7a1. That block is resolved, as shown below.

## Prior block resolution

- I enumerated every language the integration ships: the translation files `da de en fi nb sv` and the `topology._TRANSLATIONS` tables `da de fi nb sv`. The new keys are the 44 en.json leaves under `room_source_[ab]_*` (config-flow pickers) and the six `Room heat source A|B surface temperature|power|firing or on/off` slot labels. At the head no language misses any key, and none holds the English text (`ev/translation_enumeration.txt`).
- Null control, `topology.py`: I deleted the `_DE` "Room heat source A surface temperature" entry, the prior block's own example. `tests/features_surface.py` then went from `ALL 826 FEATURE CHECKS (surface) PASSED` to `1 of 826 ... FAILED`: `FAIL every D12 setup row reads the same plant in every language ... [room sources A stored, B instant/de: English labels ['room_source_a_surface_entity']...]` (`ev/null_de_topology_features_surface.log`).
- Second null control: I deleted the `_FI` "Room heat source B firing or on/off" entry. The same check fails with `.../fi: English labels ['room_source_b_flag_entity']`, so the B slots are reached too (`ev/null_fi_b_features_surface.log`).
- Null control, translation files: I deleted `options.step.building.sections.room_source.data.room_source_a_surface_entity` from de.json. `tests/entities.py` then printed `FAIL de.json has exactly strings.json's keys` and `FAIL every flow field has a label where the frontend looks, in de.json [1 of 447 render the raw key ...]`. The summary was `2 of 3228 ENTITY CHECKS FAILED`, rc 1 (`ev/null_dejson_entities.log`). Its other `FAIL a3:/a4:/hb:` lines are self-test perturbation sub-runs; the ciproxy RESULT notes the same lines inside an rc-0 run.
- Mutation proof of the delta: the two deletions above are the delta's production lines. Each one is killed by the check the body names. `vacuous_probe.py` at the head prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.log`).

## Evidence

- Head: PR #4353 head read over REST is 86d835f9e962fd0744ae68e79615a72bddc40e78, the head I measured. The body's `## Head` names it.
- Merge with main: `git merge-tree --write-tree origin/main 86d835f9` gives rc 0 with origin/main at 3b50a93ddc92, so there is no conflict (`ev/merge_tree.txt`).
- card_drift, re-run by me (Node v22.23.5, `tests/plan_view.py` run first in each tree):
  - head vs merge base f68df35f: `identical in all 50 states`, rc 0.
  - head vs origin/main 3b50a93d: `identical in all 50 states`, rc 0.
  - merge base f68df35f vs its first parent 78d56ed8: `identical in all 50 states`, rc 0.
  - merge base vs origin/main: `identical in all 50 states`, rc 0.
  - The `setup_single_buffer (unclaimed)` drift that cloud CI saw against base 841de52392 at c890799f does not reproduce at this head or at the merge base. No claim is owed, and none was made. `tests/golden/`, `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched against the merge base (`ev/card_drift_*.log`, `ev/cd_base_*.log`).
- CI: GitHub CI is starved. The cloud CI ref `ciproxy/4353-86d835f9` RESULT.md reads `VERDICT: PASS` at exactly 86d835f9e962fd0744ae68e79615a72bddc40e78 (main f68df35f): `run.sh rc=0 MODE: SCOPED -- 34 script(s) run, 9 scoped out`, 83 self-tests rc 0, structure rc 0, policy_lint and brief_lint rc 0, closure-no-copies rc 0 (`ev/ciproxy_RESULT.md`). I read it in place of the GitHub gate (owner ruling 2026-12-16).
- `merge_train.py classify` was not usable from this seat: `review_packet.py` reported `classify unreadable (rc 2)`, because GitHub GraphQL is unavailable from Claude Code sessions. The packet's REST check digest has every check success or skipped except `tests / nightly-status`. That check is not in the `merge_train.py owed-reds` set (`ev/owed_reds.txt`), so it is not owed an answer and blocks nothing.
- The body's `## Red checks` answers the `tests / fast (3.14)` red at the earlier head c890799f (card_drift against base 841de52392, main's own drift).
- D12: the delta adds two `_d12_rows` (`room sources A stored, B instant` and `room sources A instant, B stored`). Between them they put all six role labels on the language axis in every `_TRANSLATIONS` language, and the null controls above show those rows bite. The delta reaches no other D12 axis.
- `tests/features_surface.py` at the head: `ALL 826 FEATURE CHECKS (surface) PASSED` (`ev/features_surface_head.log`).
- Translation quality: I checked that the strings are present and non-English, not their linguistic quality.
- The head is in `ev/HEAD.txt`.
