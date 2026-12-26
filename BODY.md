R12-TEXT-comments-tooling, the tools/ half (groups issues #4382 #4383 #4385 #4386 #4390 #4391 #4392 #4396 #4397 and the late D5-s5/s6/s10 findings). Comments, docstrings and usage text under tools/ only; no file outside tools/ is edited.

Stacked on 25e21cba8e36db9b252c6994eee083f595340870 (handoff-wip/r12-batch-tools2) merged with 266b007092f0f92ba9a32388a397227a610d4a72 (batch F). The diff of this work alone is the commit on top of that merge.

Each finding was re-verified at this base; sentences already true were not edited.
- Cured before this change: D5-k3-52, D5-k3-53, D5-k3-69, D5-k1-49, D5-k2-24, D5-k2-31.
- Not done, file outside tools/: D5-k1-45 (.claude/hooks/pre-edit.sh). The tests/, dev/audit/harnesses and .claude/workflows/web-fix-wave.js parts belong to the sibling half fix-r12-text-comments-tooling-tests or are outside this half.
- Left in code strings (not comments): D5-k3-98 (one N5-2 plant test-case string), D5-k3-101 (the TRIGGERS string in tools/ci/ruleset_cutover.py still cites DESIGN-REVIEW.md), D5-k3-129 (two tools/site/day_chart.mjs self-test messages say "design note"), D5-k2-34 (a tools/pr/gh_comment.py self-test string cites tools/audit/briefs/fixer.md).
- The finder's C5 counter does not strip // markers: on tools/policy/policy_lint.mjs it still prints hits that are zero once the markers are stripped.

## Round 2

Repairs the findings of the review of 1f8f10500d478c3cb001023bbe43cf8b93ecd3e2 (comment-false): items 1 to 17, then a re-read of every sentence the first commit changed for split sentences that no longer parse or lost their meaning. Prose only.
- Python files equal cf72e91a17 as ASTs with docstrings blanked and shell files print the same under `bash --pretty-print`. The JavaScript comparison used a line stripper, which leaves one difference, a block comment in tools/site/day_chart.mjs.
- Noted, not changed (same printed range at cf72e91a17): the usage text `train.sh` prints omits the `add ... --only` paragraph, and `bus.sh` prints only part of its synopsis.
- D5 seat s2 stays over its cap (4577 of 4500). This base already holds tools/release/** outside s2, so 69b4891c's lines do not apply; no scope edit.
- The two INERT READS in tests/closures.json are outside this half and left to the closures autofix.

## Head

330d9deca0c159d74729bff24a84acd829ecdc6f

## Mutation proof

n/a: comments, docstrings and usage text only. Python files compare equal to their base as ASTs with docstrings blanked; shell and JavaScript files compare equal with comment lines and trailing comments dropped.

## Null control

At the base tree the finding sentences read as the issues quote them; the cured list above is what was already true there.

## Figures

none

## Red checks

Not opened as a pull request. At this head tests/entities.py, policy_lint.mjs and its --budgets, brief_lint.mjs, rules_sync.mjs --check, check-wave-script.mjs and tests/structure.py exited 0 locally. The body lint's red history was not read in this box. The code gate was not run (owner ruling: scoped). Scoped prepr.sh refuses these, none repairable inside this half:
- check scopes: D5 s2 is over its 4500-unit cap, and by the same count at the base commit. 69b4891c's lines move tools/release/** out of s2, which this base's s2 does not hold, so they do not apply; no scope edit made.
- ci predict, seat self-test: r10_deeplink_mutants.py R6_more_info_instead_of_nav anchor failure; its --self-test fails the same way at the base.
- ci predict, INERT READS tests/entities.py: predicted for tools/audit/seat/row_position.py and run_twins.py because they changed beside siblings entities.py lists; the repair is ci_predict.py --apply-inert on tests/closures.json, outside this half. Not run.
- At the round-1 head: tools/audit/check_scopes.py --self-test fails the same arms with the base copy of the tool. tools/audit/seat/pr_args.sh --self-test was stopped at its time limit with no failure up to then.

- ci predict, AGREEMENT UNMERGED against origin/main bb113e71a625d0147772f1ef50977e09192b802e: the head does not merge. tools/ci/selftest_closures.json conflicts already at cf72e91a17 (the stacked base); tools/audit/seat/r10_deeplink_mutants.py conflicts with this work's comment edits, from the round-1 commit on. Not merged here.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
