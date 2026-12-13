Supersedes #4274 (Dependabot, branch dependabot/github_actions/actions-faac4063df, commit 76fdade680), which cannot carry the test pin its setup-node bump moves. The five workflow files are that commit unchanged (cherry-picked); the only addition is the one pin in `tests/entities.py`.

| action | old | new |
|---|---|---|
| github/codeql-action/upload-sarif | 915412ff23e8b7659517e607487dbeae018f2934 (4.39.5) | 819595899d1cfe1cc8699600736abce75d59edb3 (4.39.6) |
| github/codeql-action/init | 915412ff23e8b7659517e607487dbeae018f2934 (4.39.5) | 819595899d1cfe1cc8699600736abce75d59edb3 (4.39.6) |
| github/codeql-action/analyze | 915412ff23e8b7659517e607487dbeae018f2934 (4.39.5) | 819595899d1cfe1cc8699600736abce75d59edb3 (4.39.6) |
| actions/setup-node | 949feb2413d6458794dcd2491c4babbbce0c15c1 (7.1.0) | 8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce (7.2.0) |

#4274's red check was `tests / fast (3.14, 1/4)`: `tests/entities.py` pins the graders-head-copy job's setup-node SHA, and the bump moved it. The pin at `tests/entities.py` (the `graders-head-copy` job snippet) now carries the new SHA. The check is neither weakened nor removed. Historical audit recordings under `dev/audit/` that quote the old SHA are records, left as written.

Proof is scoped prepr (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1); CI runs the full gate for a .github change.

No VERSION, manifest version or RELEASE_NOTES heading change.

## Head

Cut from origin/main 3a96a0182ae717f38b73eef2bdaf41647175c013 (not moved at dispatch). Code tip at the time of writing: 690cf26d1d30e365bc141443a8fba00c75236b5f.

## Mutation proof

n/a: no production code under custom_components/; the change is workflow pins plus one pin literal. The pin's own killing check is the null control below.

## Null control

`PYTHONPATH=tests/hastub python3 tests/entities.py` at the tip: `ALL 3084 ENTITY CHECKS PASSED`.

Null control: with one hex digit of the setup-node SHA in the `graders-head-copy` job of tests.yml edited locally (8fccf151e3ba to 8fccf151e3bb), the same command prints `3 of 3084 ENTITY CHECKS FAILED`, among them `FAIL every pinned grader given a token runs its own copy under the Actions token on the pull request` and `FAIL and any edit to the arm's job, or to what reaches it, disarms it (null control) [mismatch at head: graders-head-copy.steps[5].uses ('actions/setup-node@8fccf151e3bb...' != 'actions/setup-node@8fccf151e3ba...')]`, plus the one-canonical-SHA check. The edit was reverted; the tree is clean.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
