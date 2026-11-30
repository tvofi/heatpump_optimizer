Fix review: merge 74ddac4d95fbff46efa2cfded45f28c12e84c335

bus-nonce: 056a1f9f132309a094df32f8bbe83b96
pending-ci: gate

Round 1 (first round: there is no reviewed head).

## Evidence

- RESULT: `python3 tools/audit/seat/selftest_absorb.py --self-test` at the head prints `selftest_absorb self-test: 112 checks, 0 failed`. Every mutant in its MUTANTS table is killed by its aimed check: the guard arms, the land arms, the workflow pin, and the absorb and verify arms (ev/selftest_absorb.txt).
- RESULT: `python3 tools/audit/seat/beat_jobs.py --self-test` prints `beat_jobs self-test: 311 checks, 0 failed`. `absorb_pushes` (the row handed `--push` again) is killed (ev/beat_jobs.txt).
- RESULT: `bash tools/pr/app_push.sh --self-test` prints `237 checks, 0 failed` (ev/app_push_base.txt). My mutant `mint_id_ignored` pins `id="hpo-author"` in `tools/pr/app_mint.sh`. It reads `237 checks, 1 failed` on `app_mint.sh: MINT_ID=hpo-approver reads hpo-approver...`, and the null control stays ok (ev/app_push_mint_id_ignored.txt). The file was restored.
- RESULT: my own plants against `workflow_defects`, beyond the self-test's ten: persist-credentials true, the record-writer environment dropped, pull-requests write, the top-level `permissions: {}` dropped, a `head_branch` read in the job `if`, an extra secret, and the trigger branches widened to `'**'`. All seven are killed. The eighth, replacing `{ set +x; }` with `set -x`, survives (ev/my_workflow_mutants.txt; see Findings).
- RESULT: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- RESULT: `git merge-tree --write-tree origin/main 74ddac4d95fbff46efa2cfded45f28c12e84c335` exits 0 (ev/merge-tree.txt). origin/main is da9dee36 and the merge base is 7a381f1b. The head is behind main but merges cleanly.
- RESULT: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- RESULT: the three-dot diff touches no `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/`, claim file or `custom_components/` path (ev/diff-files.txt). Step 4 (claims against drift) has nothing to compare: no solver path is in the diff.
- RESULT: the `tests/closures.json` movement is earned. The diff adds `.github/workflows/selftest-absorb.yml` to the two closures that read `.github/workflows/`. The other changes are four `seconds` timing fields, which are re-record noise and not budgeted. The `tools/ci/selftest_closures.json` movement is the `selftest-absorb` step's measured read set, which grows because the step's self-test now runs `policy_lint.mjs` (`body_contract`) and reads CODEOWNERS and the new workflow. Those are the added reads listed.
- RESULT: the body's figures re-derived at the head: 112/0, 311/0 and `STRUCTURE RATCHET PASSED`. I did not re-run the Linux closure derivation (`615 files`) or `record --step selftest-absorb`; CI's `tests / closures` and `instrument-self-tests` grade those.
- RESULT: mandate 6893738184 (scope all, until 2026-12-15) is in the tree. The body cites it for the code-owned approval, and the merge itself stays behind the ruleset's code-owner review.
- Finder's harness: none named. This PR is a governance-actor change, not an audit finding, so no finder harness applies. Its controls are the self-test's null cases (green run 44379511133 is clean with no write, and the CODEOWNERS null without the exemption line), which pass.
- Class: the guard's population is every field of a pull request that could admit a foreign or widened diff: author, head repo and ref, base, state, mergeable, and the files with their status and rename. The self-test enumerates each with a refusing case and a killed mutant. This is a one-seam class (the one table pull request).

## Findings

- Survivor of my own plant: replacing the step's `{ set +x; } 2>/dev/null` with `set -x` reads clean to `workflow_defects`, so the no-trace line is unpinned. Carry: dismissed: the default `run` shell (`bash -e {0}`) does not trace, so the line is a guard against a later edit, not a live exposure. GitHub masks the PEM and APPID secrets in logs, and the minted tokens exist only as mode-600 header files handed to curl with `-H @file`, never echoed. A pin is cheap but closes no reachable leak at this head.

## Notes

- Note: stale-body: `## Mutation proof` names `foreign_rebodied` and `wf_cancel_in_progress`, which are not in the head's MUTANTS table. The table holds `foreign_written`, and the workflow plant is named `a pass cancelled`. It also counts "eight plants" where `workflow_cases` has ten. `mint_id_ignored` is a mutant of `tools/pr/app_mint.sh`, killed by `app_push.sh --self-test`, not by `selftest_absorb.py`. I re-ran it and it is killed. Carry: dismissed: paperwork only. Every named arm has a killed mutant under its head name.
- Note: ruling-unrecorded: the body and the code cite "owner ruling 2026-11-29, option 1" (D1/D2), but `dev/programme/RULINGS.md` at main and at the head has no 2026-11-29 entry. The code-owned approval rests on mandate 6893738184, which is in the tree. Carry: dismissed: recording a ruling verbatim is the orchestrator's record duty (`delivery-status-tracking.md`), not this diff's code, and the merge stays behind the ruleset's code-owner review.

## CI

- RESULT: `merge_train.py classify 74ddac4d95fbff46efa2cfded45f28c12e84c335 --pr 3972` printed `WAIT ... pending: gate red: none` on every run from 00:50:45 to 01:25:51 UTC, one run a minute (ev/classify-log.txt). No required red at the head. The render-time `gate failure` and `nightly-status failure` in the packet digest are superseded by classify's live read (`required-wait` advisory). `nightly-status` is not in the `owed-reds` set (ev/owed-reds.txt), so it is owed no answer here.
