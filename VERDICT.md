Fix review: merge e437577fa2eab13c0f0a792a5a77de2e30208410

bus-nonce: 9e63780445d32f5caf5873ffe6f28448
pending-ci: gate

Round 4 by verdict count: blocked at b0e56a52, blocked at 7a073f7e, merge at 74ddac4d95 (probe/rev-3972-056a1f9f), and this one. It is a delta round, not a re-cut: the merge verdict at 74ddac4d95 carries (step 12), and the delta from that head is two merge commits of main.

## Evidence

- RESULT: `review_carry.py 74ddac4d95fbff46efa2cfded45f28c12e84c335 e437577fa2eab13c0f0a792a5a77de2e30208410` prints `review_carry: CARRY` (0 of 2 branch-only commits are non-merge) (ev/review_carry.txt).
- RESULT: the PR's own three-dot diff at 74ddac4d95 and at this head differs only in hunk-offset lines (`@@` headers in `dev/audit/config/bugclasses.json` and `tests/closures.json`). No content line differs (ev/diffdiff.txt, 28 lines, all `@@` pairs).
- RESULT: the main merge's resolution is git's own. `git merge-tree --write-tree 74ddac4d95 fd489d1698` gives tree ec5faca995, which equals faeb7393's tree and this head's tree (ev/merge-resolution.txt). There is no hand resolution and no `custom_components/` delta, so nothing widens the review.
- RESULT: `git merge-tree --write-tree origin/main e437577fa2eab13c0f0a792a5a77de2e30208410` exits 0 (ev/merge-tree.txt).
- RESULT: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- RESULT, re-run at this head (worktree): `selftest_absorb.py --self-test` prints `112 checks, 0 failed`, `beat_jobs.py --self-test` prints `311 checks, 0 failed`, and `tests/structure.py` prints `STRUCTURE RATCHET PASSED`. These match the body's figures (ev/selftest_absorb.txt, ev/beat_jobs.txt, ev/structure.txt).
- RESULT: the prior blocks are resolved at this head, re-checked by my own mutants (ev/mutants.txt). `open_refused_green` (open-refused returning rc 0) is killed by the POST 422 and PATCH 403 land cases. `mint_id_ignored` (`tools/pr/app_mint.sh` pinned to `hpo-author`) is killed: `app_push.sh --self-test` reads 237 checks, 1 failed. The b0e56a52 blocks, the per-head approval and the foreign-PR force-push, are pinned by `approve_any_head` and `foreign_written` in the head's MUTANTS table, which the self-test runs (112/0).
- RESULT: the three-dot diff touches no `VERSION`, manifest, `RELEASE_NOTES.md`, `tests/golden/`, claim file or `custom_components/` path.
- Finder's harness: none named. This is an owner-ruled governance actor (R11-SELFTEST-SCOPE-P3), not an audit finding. Its controls are the self-test's null cases: green run 44379511133 is clean with no write, and the CODEOWNERS null without the exemption line.
- CI at this head: `merge_train.py classify` printed `WAIT ... pending: gate red: none` on every poll from 08:36Z to 09:06Z (ev/classify.log). Polling stopped after about 30 minutes, so the verdict carries `pending-ci: gate`. The check runs were queued at review time (ev/checks.txt).

## Findings

- Residual: two of my mutants are killed only by the MUTANTS table's site-presence check, not by behaviour. `guard_type_any` drops the `"Bot"` type compare from the author guard. It is near-equivalent, because the App's numeric id is unique to the account. `pending_422` counts a 422 merge refusal as `pending` (green) rather than red; only HTTP 500 drives the "any other merge refusal is red" case. In both, the impact is at most a delayed red on the next pass, which re-reads live state. Carry: dismissed: no admission is widened; the site check refuses an edit to either line without a re-cut of the table
- Residual: the workflow's `{ set +x; }` no-trace line stays unpinned (the survivor already dismissed at 74ddac4d95). Carry: dismissed: the default `run` shell does not trace, secrets are masked, and tokens ride mode-600 header files

## Notes

- Note: stale-body: `## Mutation proof` still names `foreign_rebodied` (the table holds `foreign_written`) and "eight plants" (`workflow_cases` has ten). Carry: dismissed: paperwork; every arm has a killed mutant under its head name
- Note: code-owned: the diff touches `.github/` and `.github/CODEOWNERS`. The body claims the approval under mandate 6893738184, and the ruleset's code-owner review still gates the merge. Carry: dismissed: paperwork; the merge stays behind main-protect's code-owner rule
