Fix review: blocked 1fda195a3653aa0dbe5369f1331f59472edce7f4 ci-red: gate red via pr-contract's Dependabot contract over tests / nightly-status, main's failed nightly run 46208530028, not this diff

bus-nonce: 0cdcc71313d81a0add1e8187a5977cde

## Block

The code is sound and I would return `merge` on a green head. The block is CI only. `merge_train.py classify 1fda195a3653aa0dbe5369f1331f59472edce7f4 --pr 3963` exits 1: `RED 1fda195a3653aa0dbe5369f1331f59472edce7f4 pending: none red: gate`. `gate` fails only on `pr-contract / pr-contract`. That job's Dependabot contract (`tools/policy/dependabot_contract.mjs`) refuses because `tests / nightly-status` is red at this head, and a bot body cannot carry `## Red checks`. `tests / nightly-status` reads main's scheduled nightly run 46208530028 (2026-11-29T00:53Z, head 6050fc1). In that run mutation-ledger (1-4), mutation-nightly, nightly-ha (2025.2.0, stable) and slow failed. That state is main's, and nothing in this two-file workflow-pin diff reaches it. The head goes green once a concluded nightly on main is green, and nothing needs to change on this branch. A re-dispatch at this head is then a carry of this review (same diff).

## Evidence

- Round 1, full scope (no prior reviewed head). Head reviewed: 1fda195a3653aa0dbe5369f1331f59472edce7f4 (ev/HEAD.txt). Base b34a7a2386fce8a0d095fdcbfb2768c8f36d2356. The role-file diff against origin/main is empty.
- Diff: .github/workflows/codeql.yml (3 pins) and .github/workflows/hassfest.yml (1 pin), +4/-4 (ev/diff.txt). No production line, VERSION, manifest version or notes heading is moved (also CI's `no version edit` line).
- Pin authenticity, re-derived with git ls-remote (ev/codeql-tags.txt, ev/ha-master.txt): 915412ff23e8b7659517e607487dbeae018f2934 is the peeled commit of github/codeql-action tag v4.39.5, and the old 33d7b85d is v4.39.3^{}, which matches the `# v4` comment and the body's 4.39.3 -> 4.39.5. 9e9565e68f5a70d874202871f4c4064d23814235 is home-assistant/actions refs/heads/master, which matches `# master`.
- Upstream hassfest range 86d45647..9e9565e6 changes only that repository's own CI, release-drafter and helpers/version files. hassfest/ itself is unchanged (ev/hassfest-upstream-diffstat.txt), so the action this repository runs behaves the same.
- Every codeql-action and home-assistant/actions reference under .github at the head is on the new SHA, with none left on the old (ev/pins-at-head.txt).
- Mutation proof: this is a workflow-pin bump with no production line, so no mutant is drawable (`changed_lines`). The bumped actions themselves ran green at this head: codeql / Analyze (actions, javascript-typescript, python) and hassfest / hassfest.
- No finder's harness, null control, claim-file drift or figure is in scope: the body is Dependabot's and quotes only upstream release notes.
- Merges with origin/main: `git merge-tree --write-tree origin/main 1fda195a3653aa0dbe5369f1331f59472edce7f4` gives rc=0, tree 71194e06 (ev/merge-tree.txt).
- CI: classify printed WAIT from 12:56 to 13:26 UTC (ev/classify-poll.log), then RED with red: gate (ev/classify-final.txt). The red chain is in ev/red-chain.txt.
- `gate` is in the owed-reds set. Its cause is upstream of this head (main's nightly), so no `## Red checks` answer is owed by this diff, and a bot cannot write one by contract.
