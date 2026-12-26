R12-TEXT-comments-tooling, the tools/ half (groups issues #4382 #4383 #4385 #4386 #4390 #4391 #4392 #4396 #4397 and the late D5-s5/s6/s10 findings). Comments, docstrings and usage text under tools/ only; no file outside tools/ is edited.

Stacked on 25e21cba8e36db9b252c6994eee083f595340870 (handoff-wip/r12-batch-tools2) merged with 266b007092f0f92ba9a32388a397227a610d4a72 (batch F). The diff of this work alone is the commit on top of that merge.

Each finding was re-verified at this base; sentences already true were not edited.
- Cured before this change: D5-k3-52, D5-k3-53, D5-k3-69, D5-k1-49, D5-k2-24, D5-k2-31.
- Not done, file outside tools/: D5-k1-45 (.claude/hooks/pre-edit.sh). The tests/, dev/audit/harnesses and .claude/workflows/web-fix-wave.js parts belong to the sibling half fix-r12-text-comments-tooling-tests or are outside this half.
- Left in code strings (not comments): D5-k3-98 (one N5-2 plant test-case string), D5-k3-101 (the TRIGGERS string in tools/ci/ruleset_cutover.py still cites DESIGN-REVIEW.md), D5-k3-129 (two tools/site/day_chart.mjs self-test messages say "design note"), D5-k2-34 (a tools/pr/gh_comment.py self-test string cites tools/audit/briefs/fixer.md).
- The finder's C5 counter does not strip // markers: on tools/policy/policy_lint.mjs it still prints hits that are zero once the markers are stripped.

## Head

1f8f10500d478c3cb001023bbe43cf8b93ecd3e2

## Mutation proof

n/a: comments, docstrings and usage text only. Python files compare equal to their base as ASTs with docstrings blanked; shell and JavaScript files compare equal with comment lines and trailing comments dropped.

## Null control

At the base tree the finding sentences read as the issues quote them; the cured list above is what was already true there.

## Figures

none

## Red checks

Not opened as a pull request. tests/entities.py, policy_lint.mjs, brief_lint.mjs, rules_sync.mjs --check, check-wave-script.mjs and tests/structure.py exited 0 locally. The code gate was not run (owner ruling: scoped). Scoped prepr.sh refuses these, none repairable inside this half:
- check scopes: D5 s2 is over its 4500-unit cap, and by the same count at the base commit. 69b4891c's lines move tools/release/** out of s2, which this base's s2 does not hold, so they do not apply; no scope edit made.
- ci predict, seat self-test: r10_deeplink_mutants.py R6_more_info_instead_of_nav anchor failure; its --self-test fails the same way at the base.
- ci predict, INERT READS tests/entities.py: predicted for tools/audit/seat/row_position.py and run_twins.py because they changed beside siblings entities.py lists; the repair is ci_predict.py --apply-inert on tests/closures.json, outside this half. Not run.
- tools/audit/check_scopes.py --self-test fails the same arms with the base copy of the tool. tools/audit/seat/pr_args.sh --self-test was stopped at its time limit with no failure up to then.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
