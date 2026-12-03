Fix review: merge 73ce3c7d220f89676809ddf7b108ca605c3d7204

bus-nonce: 2bb556e71809ee2485e1a1cb0ae47176

## Evidence

Round 1, full review (first verdict on this PR). Head reviewed 73ce3c7d220f89676809ddf7b108ca605c3d7204, equal to the PR's live head when the verdict was written (ev/HEAD.txt). Merge base 69c36b44489d7f647ab64725fc361f0b33a6f4a2.

- RESULT: CI `merge_train.py classify 73ce3c7d22 --pr 4052` printed `GREEN 73ce3c7d220f89676809ddf7b108ca605c3d7204 pending: none red: none`, rc=0 (ev/classify.txt). The packet's only red was `tests / nightly-status`. That check is not in `merge_train.py owed-reds`, so it is owed no answer and blocks nothing. The body answers it anyway.
- RESULT: `git merge-tree --write-tree origin/main <head>` returned rc=0 (ev/merge_tree.txt). `tests/closures.json` was resolved by its ledger driver (LEDGER-MERGE: resolved), so no conflict.
- RESULT: Role contract is current. `git diff <mb>...origin/main -- dev/governance/roles/` touches only fixer.md; fix-review.md is unchanged.
- RESULT: Untouched by the diff: `VERSION`, the manifest, `RELEASE_NOTES.md`, `tests/golden/`, both claim files. No golden fixture moved, so there was no drift to compare.
- RESULT: Head checks, run locally under `PYTHONPATH=tests/hastub`: `tests/config_flow_steps.py` ALL 763 PASSED; `tests/entities.py` ALL 2858 ENTITY CHECKS PASSED (ev/cfs_head.log, ev/head_entities.py.log). The `FAIL` lines in those logs belong to self-tests' negative cases and print at the head as well; each run's summary line is the measurement.
- RESULT: Mutation proof. Each mutant was planted in a separate detached worktree at the head, and every one is killed (ev/mutants_M*.txt, ev/mut_*.log):
  - M1, the held-id guard in `identity_update` disabled: entities.py fails 1 of 2858 ("an identity edit whose id another entry holds leaves the id alone ... (#1799 B1)"). config_flow_steps.py passes it (ALL 763), as the body states.
  - M2, the unchanged-identity guard disabled: config_flow_steps.py fails 1 of 763 ("the after-save close choice creates the entry result with the same keys"), and entities.py fails 1 of 2858 ("the close choice ends the dialog with a create_entry, as before").
  - M3, `_save` made to write whatever `identity_update` returns: config_flow_steps.py fails 1 of 763 (same check as M2).
  - M4, the `DEPRECATED_USE` clause removed from `deprecation_reports`: entities.py fails 1 of 2858 (the new 2026.12 deprecation check).
  - M5, the package-name match dropped, so any integration's report counts: entities.py fails 1 of 2858 (the same check's foreign-integration null control).
  - M6, the action's `floor` branch disabled: entities.py fails 1 of 2858 ("both nightly-ha matrices run exactly the floor and the latest stable ...").
  - M7, the floor tag hard-coded to `2025.2.0` instead of read from hacs.json: entities.py fails 1 of 2858 (same check).
- RESULT: Upstream wording, re-derived. `homeassistant/helpers/deprecation.py` (/opt/hpo/venv-ha, 2026.11.3) `_print_deprecation_warning_internal_impl` logs every integration-attributed deprecation (constant, alias, function, class) with the one format `"The deprecated %s %s was %s from %s.%s..."`. `DEPRECATED_USE` (`The deprecated \w+ \S+ was \w+ from (\w+)\.`) matches both its custom and built-in branches, so the class the body claims (helpers.deprecation's report naming an integration) is one format and covered. The no-integration branch names no package, which is correctly not read.
- RESULT: Nightly lanes at the head:
  - `tests / nightly-ha (floor)`, job 144374455179: "Home Assistant image for the floor arm: 2025.6.0", which equals hacs.json's `homeassistant`. `log:no_deprecated_member [0 line(s)]`, ALL 66 checks PASSED.
  - `tests / nightly-ha (stable)`, job 144374454877: `log:no_deprecated_member [0 line(s)]`, ALL 66 checks PASSED.
  - Excerpts are in ev/nightly_*_excerpt.txt. The floor arm is the first run of the lane at the declared 2025.6.0 floor, as the body says.
- RESULT: The three callers spread `**identity_update(...)` into `async_update_entry`. An empty mapping leaves `unique_id` out, which is the same as upstream's "not given". `_save` keeps its explicit guard. No `homeassistant.helpers.typing` import remains in `custom_components/`, and the one remaining `UNDEFINED` mention (config_flow.py:796) is voluptuous', not Home Assistant's. The harness's removed sentinel skip has no remaining caller passing the sentinel.
- RESULT: `tests/ha_floor_names.json` still records `helpers.typing` answers that production no longer reaches. The snapshot is a fail-closed answer table read per question, so extra recorded answers are inert, and CI's `tests/entities.py` floor check is green. This is not a defect.
- RESULT: Structure budgets: `class_excess_loc` 17046 -> 17045 and `module_excess_loc` 21798 -> 21795, both down and no raise. The moves come from deleting the sentinel plumbing and docstring lines. I did not re-run `structure.py --record`; this relies on CI's gate (green).
- RESULT: Mutation ledger: two pins were deleted with the lines they anchored, and two were re-pinned by `mutation-autofix` at the replacement lines. M2 and M3 above confirm config_flow_steps.py kills both new sites, matching the new `killed_by` files.
- Not re-derived by me: the body's real-HA `ha_contract.py --contracts-only` figures (base 2 of 70 FAILED, head ALL 68 PASSED at 2026.12.0; head ALL 68 at 2025.6.0) and the 104-of-113 module import probe. No 2026.12.0 or 2025.6.0 venv exists on this seat. The nightly stable lane's 0 deprecation lines at the head is the independent read of the same claim.
- Harness: this PR fixes a CI-lane red, and no finder's harness is named. The lane itself (`nightly-ha`, run at the head on both arms) is the measuring instrument, read above. The class rule is the one upstream log format, enumerated above from source.
- Forward-carry: the body states none, and I found none owed.

## Findings

none
