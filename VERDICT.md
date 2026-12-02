Fix review: merge de4c56f8a99f9dd7a3a4de2fe79b96fb9fafeff1

bus-nonce: 37a8318ef0ad21702f79f3c9b550a2cb
pending-ci: gate

## Round

First round (no reviewed head). Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT head: measured de4c56f8a99f9dd7a3a4de2fe79b96fb9fafeff1, the PR's head and the body's `## Head` (ev/HEAD.txt).
- RESULT merge: `git merge-tree --write-tree origin/main de4c56f8a9` rc=0 at origin/main c33242b84f, which is also the merge base (ev/merge_tree.txt).
- RESULT untouched: VERSION, manifest, RELEASE_NOTES.md and tests/golden/ have an empty three-dot diff (ev/untouched.txt). The PR claims no fixture, so step 4 has nothing to compare.
- RESULT mutation (brief DIRTY arm): I restored the old sentence in `cloud_dispatch.py` `_prompt`, and `--self-test` printed `188 checks, 1 failed`, naming the DIRTY check. A second mutant (`fixer.md step 6` changed to `step 7`) was also killed. Unmutated: `188 checks, 0 failed` (ev/mutant_brief*.txt, ev/selftest_head.txt).
- RESULT diff mutants: `mutant_run.py --diff c33242b84f...HEAD --list` prints the 4 the body names (ev/mutant_list.txt). The body's `## Unpinned sites` answers the 3 survivors. I agree that CMP_BOUND/CONST_SWAP at :1532 are equivalent: the sentence's index is far above 1 because the prompt opens with the seat line.
- RESULT finder's harness `classify_busy_domain.py`: at 44e0b74b55 it prints corpus=34 seams=12 false=0, and at 3785b0d097 seams=0 false=0. Both match the body (ev/domain_probe.txt).
- RESULT harness null control (my own driver): with the predicate replaced by "flag nothing" the harness reads seams=34/34; with "flag everything" it reads false=4. So it moves under its own perturbation and is not void (ev/harness_null.txt).
- RESULT carry 4 demonstration reproduced: two appends to tests/golden/claimed_drift.txt give rc=1 under a driverless merge-tree and `MERGE-CLAIM: resolved`, rc=0, in the seat checkout (ev/dirty_demo.txt).
- RESULT body citations checked at the head:
  - `_TRIAGE_KEY` is anchored on PKG (custom_components) at tests/mutation_table.py:559.
  - prepr.sh:1212 passes `--max-mutants ${MUTANT_MAX:-40}`.
  - mutant_run.py:42 CMP_BOUND reads "the first of".
  - The `git archive`/`recorded_at` sentence is kept in instruments/mutant_run.py.md:12-15.
  - fixer.md:276 still carries "name what moved at your merge base".
  - fixer.md:184 reads "never to add it and note the risk".
- RESULT budgets: `node tools/policy/policy_lint.mjs --budgets` row fixer.md reads 312/315 lines and 5191/5216 words, under cap. The fixer role pack reads ~6295 tokens against cap 6352 (ev/budgets.txt). No budget file moved.
- RESULT class (carry 4): `git grep "reports a conflict"` finds one fixer-brief site, cloud_dispatch.py:332, which is fixed here. The other hits are the reviewer brief (:1536, correctly merge-tree-only) and roster/triage history. The carries are text edits; the diff adds or changes no production predicate.
- RESULT owed-reds: ev/owed_reds.txt. `tests / nightly-status` is red at the head but outside the owed set, and the diff touches no reporter input, so it is not answered.
- RESULT classify: after about 30 minutes of polling (75 s apart) the last line still read `WAIT de4c56f8a99f9dd7a3a4de2fe79b96fb9fafeff1 pending: gate red: none` (exit 3; ev/classify_last.txt). No red was introduced, so this returns with `pending-ci: gate` for the relay to post once the head is green.
- Note: policy-approval: dev/governance/roles/fixer.md is policy, so this merge verdict does not replace the owner's approving review at the head (CLAUDE.md, 0009 step 6). The body says so under `## Approval`. Carry: dismissed: evidence, not a finding

## Findings

none
