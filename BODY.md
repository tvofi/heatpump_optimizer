R12-TEXT-comments-tooling, the tools/ half (groups issues #4382 #4383 #4385 #4386 #4390 #4391 #4392 #4396 #4397 and the late D5-s5/s6/s10 findings). Comments, docstrings and usage text under tools/ only; no file outside tools/ is edited by this work.

Stacked on 25e21cba8e36db9b252c6994eee083f595340870 (handoff-wip/r12-batch-tools2) merged with 266b007092f0f92ba9a32388a397227a610d4a72 (batch F), and merged with origin/main (d8f38327b87267b91f14ac81d5583ce166e986e0, v11.3.1).

Each finding was re-verified at the stacked base; sentences already true were not edited.
- Cured before this change: D5-k3-52, D5-k3-53, D5-k3-69, D5-k1-49, D5-k2-24, D5-k2-31.
- Not done, file outside tools/: D5-k1-45 (.claude/hooks/pre-edit.sh). The tests/, dev/audit/harnesses and .claude/workflows/web-fix-wave.js parts belong to the sibling half fix-r12-text-comments-tooling-tests or are outside this half.
- Left in code strings (not comments): D5-k3-98 (one N5-2 plant test-case string), D5-k3-101 (the TRIGGERS string in tools/ci/ruleset_cutover.py still cites DESIGN-REVIEW.md), D5-k3-129 (two tools/site/day_chart.mjs self-test messages say "design note"), D5-k2-34 (a tools/pr/gh_comment.py self-test string cites tools/audit/briefs/fixer.md).
- The finder's C5 counter does not strip // markers: on tools/policy/policy_lint.mjs it still prints hits that are zero once the markers are stripped.

## Round 2

Repairs the findings of the review of 1f8f10500d478c3cb001023bbe43cf8b93ecd3e2 (comment-false): items 1 to 17, then a re-read of every sentence the first commit changed for split sentences that no longer parse or lost their meaning. Prose only.
- Merged origin/main (d8f38327b87267b91f14ac81d5583ce166e986e0, v11.3.1) into 330d9deca0c159d74729bff24a84acd829ecdc6f, resolving the two conflicting files while preserving both sides' intent:
  - tools/audit/seat/r10_deeplink_mutants.py: kept origin/main's updated X25 anchors and this branch's `#2452` comment edit; matches origin/main as an AST with docstrings stripped, and `r10_deeplink_mutants.py --self-test` exits 0 (`615 checks, 0 failed`).
  - tools/ci/selftest_closures.json: kept origin/main's 57602b4ec8 closure additions (`tools/audit/seat/content_guard.py`) while keeping `tools/audit/seat/codeql-triage-poll.sh` removed in the 7 conflicting hunks; `selftest_scope.py static` exits 0 (`144 gated step(s), 0 problem(s)`) and `selftest_scope.py --self-test` exits 0 (`186 checks, 0 failed`).
- Python files from the round-1/2 edits match their base as ASTs with docstrings blanked, and `tools/audit/seat/r10_deeplink_mutants.py` matches origin/main as an AST with docstrings blanked. Shell files pass `bash -n` with unchanged non-comment code prefixes.
- Noted, not changed (same printed range at cf72e91a17): the usage text `train.sh` prints omits the `add ... --only` paragraph, and `bus.sh` prints only part of its synopsis.
- D5 seat s2 stays over its cap (4577 of 4500). This base already holds tools/release/** outside s2, so 69b4891c's lines do not apply; no scope edit.
- The two INERT READS in tests/closures.json are outside this half and left to the closures autofix.

## Head

fe39ece68414a81d92d21b2bced6230bc0b520a2

## Mutation proof

n/a: comments, docstrings and usage text only, plus the two-file merge conflict resolution against origin/main (`tools/audit/seat/r10_deeplink_mutants.py` AST with docstrings stripped matches origin/main; `tools/ci/selftest_closures.json` passes `selftest_scope.py static` and `--self-test`).

## Null control

At the base tree the finding sentences read as the issues quote them; the cured list above is what was already true there. On `tools/audit/seat/r10_deeplink_mutants.py`, stripping docstrings yields identical ASTs against origin/main.

## Figures

none

## Red checks

Not opened as a pull request. At this head `git merge-tree --write-tree refs/remotes/origin/main HEAD`, `policy_lint.mjs`, `policy_lint.mjs --budgets`, `rules_sync.mjs --check`, `check-wave-script.mjs`, `git diff --check`, `ref_privacy.py body-lines`, `ref_privacy.py guard`, `r10_deeplink_mutants.py --self-test`, `selftest_scope.py static`, `selftest_scope.py --self-test`, and `ci_predict.py` arms (`orphans`, `layout`, `wiring`, `mutants`, `no-recording`, `under-scoped`, `left-inert`, `mutation`) exited 0 locally. The code gate was not run (owner ruling: scoped). Scoped prepr.sh / ci_predict.py report these, none introduced by this merge resolution:
- check scopes: D5 s2 is over its 4500-unit cap, and by the same count at the base commit. 69b4891c's lines move tools/release/** out of s2, which this base's s2 does not hold, so they do not apply; no scope edit made.
- ci predict, INERT READS tests/entities.py: predicted for tools/audit/seat/row_position.py and tools/audit/seat/run_twins.py because the stacked base added them beside siblings entities.py lists; repair is `ci_predict.py --apply-inert` on `tests/closures.json` (or `closures-autofix`), outside this half.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
