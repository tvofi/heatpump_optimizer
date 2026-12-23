Fix review: merge 3750a986fc7fe8a7edd8d160cd4f1651a6070adf

First round, full scope. Five action pins move in three workflows: three of `github/codeql-action` 4.39.6 to 4.39.7, `actions/create-github-app-token` 3.4.0 to 3.5.0, `actions/upload-pages-artifact` 5.0.0 to 5.0.1. No other line changes.

pending-ci: gate. The units and two `gate` jobs are green at this head, but one older `gate` (run 50915386773, 2026-12-21) still stands red as a deferral to another run, and the runs judged an older main.

## The pins

- RESULT each new sha is the commit its release tag names upstream, with a verified signature: `v4.39.7` and the moving `v4` give 536ab0cf61cd, `v3.5.0` gives acaece7d8da1, `v5.0.1` gives 184611a94951. The version comments match.
- The old shas occur in no other tracked file, so no second copy is left behind.
- `create-github-app-token` 3.5.0 makes `private-key` optional and adds a sign-in path without a key. This workflow passes `app-id` and `private-key`, and that path is unchanged. An empty key still fails unless the job holds `id-token: write`, which this one does not, and the step runs only when the key is set.
- `upload-pages-artifact` 5.0.1 changes one line of its `action.yml`: the inner upload action goes from 7.0.0 to 7.0.1.
- The CodeQL jobs at this head ran `init` and `analyze` from the new pin and passed for all three languages.
- RESULT `git merge-tree --write-tree`: exit 0 against main ed93672c0413 and against #4886's head eea0c94c1778.

## The refusing checks, each on its planted case

This pull request adds no check of its own. The checks that may refuse it are the dependency-bump contract and the auto-merge decision. I ran each on #4814's own body, commit list and paths with one thing planted, with the program of main ed93672c0413 and with #4886's (`ev/at-main-ed93672c/`, `ev/at-4886-eea0c94c/`; the script is mine, `ev/harness/planted.sh`).

Refused, exit 1, with both programs, for the planted reason:

- `other_author`: the same body authored by an account that is neither Dependabot nor the App
- `human_commit`: a second commit by a person on the branch
- `unsigned_commit`: Dependabot's commit without a verified signature
- `no_commit_list`: the commit list never supplied
- `off_path`: `tools/ci/gate.py` added to the changed paths
- `codeowners_path`: `.github/CODEOWNERS` added to the changed paths
- `red_required`: `tests / typing` red
- `red_alert`: a code-scanning alert

Controls: `clean`, nothing planted, exits 0 with both. `red_nonrequired`, only `tests / nightly-status` red, exits 1 with main's program and 0 with #4886's, which is that pull request's intended change and the dependency between the two.

The auto-merge decision (`ev/decide.txt`, `ev/owned.txt`): `semver-major` and an empty update type answer `leave`; patch and minor answer `merge`. All three paths here are named code-owned, so the App gives no approval; an unowned pip lock is the control and is not named. Its self-test: 0 failures.

## Findings

- The auto-merge workflow does not start at all: its 100 newest runs all conclude `startup_failure`, the one at this head included (50915383172, no jobs). Its last success was 2026-12-01, and its file has not changed since 2026-11-22. So the new `create-github-app-token` pin was not run by anything, and this pull request will not merge by itself. It was so before this change. The cause was not found here. Carry: #3394
- The new `upload-sarif` and `upload-pages-artifact` pins were not run at this head either: the first is skipped when the leg analyzes, the second runs only on a site deployment. Carry: dismissed: read from the upstream diff, and a failure there stops an upload and changes nothing shipped

## Not run

`tests/entities.py`, the gate and the full `policy_lint.mjs` acceptance. The cloud results above are read from the check runs, not repeated. The three files are code-owned, so tvofi's approving review is owed.
