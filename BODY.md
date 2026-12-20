Bumps four pinned actions in `.github/workflows/codeql.yml` (codeql-action `init`, `analyze`, `upload-sarif` to 536ab0cf) and `.github/workflows/pages.yml` (upload-pages-artifact to v5.0.1). Repair seat for the cloud stand-in's VERDICT FAIL (ref `ciproxy/4781-7c37cd94`, "1 of 137 closure shrink pins FAILED" in `tests/closure.py selftest`): the failure does not reproduce, at this head, at the head merged with main, at main, under the gate's env, under concurrent lane load, in a shallow clone, or in GitHub CI's own `tests / fast (3.14, 2/3)` job at this head. No pin reads the bumped action SHAs, so the bump cannot move one. The head is handed off unchanged: no commit is added, because there is no defect to fix and the brief forbids reverting the bump.

## Head

7c37cd940fdf73f36cdc81d87b0141e2d1073dc2 (the Dependabot head, unchanged), measured against origin/main 93a8170c3dcef67257f9d7cf7b89527f67badcf8 at 2026-12-20T20:20Z.

## Mutation proof

n/a: no fix commit; the diff is Dependabot's four `uses:` SHA lines, which no test reads (see `## Figures`, the pin grep).

## Null control

`python3 tests/closure.py selftest` at origin/main 93a8170c: rc=0, `ALL 137 closure shrink pins PASSED`. The same at the head reads the same, so the bump moves no pin in either direction. The pin grep's control: the new codeql SHA is found 3 times in `.github/workflows/codeql.yml`, so the grep can see a SHA where one is written.

## Figures

- `python3 tests/closure.py selftest` at 7c37cd94: rc=0, `ALL 137 closure shrink pins PASSED`.
- the same at 7c37cd94 merged with origin/main 93a8170c (merge driver installed by `python3 tests/env_drift.py --install-merge-driver`, no conflict by `git merge-tree --write-tree origin/main HEAD`): rc=0, ALL 137 PASSED.
- `PYTHONPATH=$PWD/tests/hastub GOLDEN_MODE=strict GATE_SCOPE=auto python3 tests/closure.py selftest` on the merged tree, 3 runs: 3 of 3 rc=0, ALL 137 PASSED.
- the same at 7c37cd94, 3 runs while `tests/entities.py` and `tests/harness_headers.py` ran concurrently (the stand-in's lane mix): 3 of 3 rc=0, ALL 137 PASSED.
- `git clone --depth 1` checkout of 7c37cd94: rc=0, ALL 137 PASSED.
- GitHub CI at this head, job `tests / fast (3.14, 2/3)` (job 156201930835), log line `ALL 137 closure shrink pins PASSED`; `tests / fast (3.14, 1/3)` and `3/3` success.
- `git grep -n -e 819595899d1cfe1cc8699600736abce75d59edb3 -e fc324d3547104276b827a68afc52ff2a11cc49c9 -e 536ab0cf61cdc964 -e 184611a949513b20` outside `.github/workflows/` at 7c37cd94: no match.
- origin/main 93a8170c: rc=0, ALL 137 PASSED (the null control).

## Red checks

- `gate`: red because its run reads `FAIL pr-contract / pr-contract` (run 50621673483). That job is red because the Dependabot-authored body has none of the template's headings. This body is the repair, landed when the orchestrator moves the PR. Cheaper detector: none. `pr-contract` itself is the first and cheapest check that reads a PR body, and a Dependabot body cannot be prepr-checked before it is opened.
- `tests / nightly-status`: red, not in `merge_train.py owed-reds`; no answer owed.

## Forward-carry

none

## Friction

- dev/governance/roles/fixer.md: unclear: the cloud stand-in (`ciproxy/4781-7c37cd94`) published VERDICT FAIL on a `closure.py selftest` failure that 9 local runs and GitHub CI's own job at the same head do not reproduce, and its RESULT.md keeps no run.log lines, so the failing pin cannot be named. The fixer's brief has no route for "the red does not reproduce". Carry: dismissed: a single unreproduced stand-in red, with no second instance measured.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
