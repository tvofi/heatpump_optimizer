Fix review: merge 9d6aa5a042c913268ab70eed0e64fb0ceb2ae3c7

bus-nonce: ec990f239b23592f4fe1fd0e6c162326
pending-ci: gate

Round: second review of #4256. Scope is the delta over the reviewed head `baf63fdd72f97469e6109c52872f5d55dc10794a` (fix-review.md step 12).

Note: body-stale: the body does not describe the delta. It names neither the read-back fix in `settings_index.index` nor the two new checks. Its figures are from earlier heads: `ALL 855 checks PASSED` and `ALL 873 checks PASSED`, where this head prints `ALL 875 checks PASSED`. Its `## Head` section names `7beff1983c7c` on merge base `06ec32cd4eb8`, where this head's merge base is `bc53152a0b9a`.
Note: harness-control: the docstring of `dev/audit/harnesses/settings_index_name_corpus.py` says to run the file from the pre-fix head's worktree as the control. As written, that run raises `KeyError: 'index_of'`, because that head names the helper `settings_of`. With that one name changed, the control reads `RESULT raised_or_misread=2106` of `names=2106` (`ev/corpus_prefix_baf63fdd.txt`). So the claim holds, but the stated command does not reproduce it.

## Evidence

- Previous block (`settings_index.index` raised `KeyError` when a redacted value is a substring of an option key): resolved. The delta's only production change is `custom_components/heatpump_optimizer/settings_index.py:162-168`. It reads each redacted value back by position, `(shown,) = ....values()` and then a flattened `line.values()` zipped with `found`, not by a key that the value pass may rename. Positional zip is sound here because no list can be shortened. `diagnostics.redacted`'s three passes (`_without_private_ids`, `async_redact_data`, `_without_values`) map every list item by item. Each line is a single-key map, so a renamed key cannot collide.
- Previous finding (the reviewer mutant `settings_index.py:113` `stored is not None` survived): resolved by the new check "a stored empty value reads the pre-filled default, as an unset key does".
- Reviewer mutants at this head, against `tests/config_flow_steps.py` (`ev/reviewer_mutants.py`, `ev/reviewer_mutants.txt`). All 5 were KILLED, each with `1 of 875 checks FAILED` on the check the fix names:
  - M1 `if stored is not None:`: killed by the stored-empty check.
  - M5 `if stored not in (None, ""):`: killed by the stored-empty check, on its `[]` and `{}` arms.
  - M2 reverting to the key read: killed by "an entry name inside a key opens both pages ...", with `KeyError` on `comfort`, `pump_power`, `heat_pump` and `settings`.
  - M3 key read with a `.get(key, "")` fallback: killed by the same check, which reports the misread values.
  - M4 reading the payload by its `"settings"` key: killed on the name `settings`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` at this head: `ALL 875 checks PASSED`. `cloud-setup.sh --kernels` on the same command: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels.txt`).
- Name-corpus harness at this head: `RESULT names=2102`, `RESULT raised_or_misread=0`, rc 0. At `baf63fdd72f9` (the helper-name substitution above): 2106 of 2106 (`ev/corpus_*.txt`). The harness moves under its perturbation.
- Round-note probe: `vacuous_probe.py --head 9d6aa5a042c9 --base bc53152a0b9a`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- `git merge-tree --write-tree origin/main 9d6aa5a042c9` (origin/main `8938c1bc223d`): rc 0, no conflict (`ev/merge_tree.txt`).
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and `card_claimed_drift.txt`: the three-dot diff is empty. `claimed_drift.txt` still adds exactly the one `config_flow` claim.
- `tests/structure.py` at this head: `STRUCTURE RATCHET PASSED`. In the PR's three-dot diff, `class_excess_loc` and `module_excess_loc` only move down. No other budget key changes.
- Delta outside production: tests, the harness, closures, ledger pins and main merges. These do not widen the scope (step 12), and no production delta beyond the read-back puts already-reviewed code at risk.
- The D12 matrix is unchanged by the delta. The entry-name axis that the previous block found uncovered is now driven by the four-name check and by the generated corpus.
- Not re-derived by this seat: the archscore, typing, closure, D6 and doc-claims figures and the 89-mutant driver run. The verdict does not rest on them. CI's heavy runs are cited, not re-run.
- CI: `merge_train.py classify 9d6aa5a042c913268ab70eed0e64fb0ceb2ae3c7 --pr 4256` printed `WAIT 9d6aa5a042c913268ab70eed0e64fb0ceb2ae3c7 pending: gate red: none` at every read from 03:35 to 04:08 UTC. The only job still running at the last read was `tests / closures`. The earlier concluded `gate` failures are aggregate runs that finished while jobs were still pending; classify reads no red. This verdict carries `pending-ci: gate` for the relay. The PR's live head over REST is still `9d6aa5a042c913268ab70eed0e64fb0ceb2ae3c7`.
