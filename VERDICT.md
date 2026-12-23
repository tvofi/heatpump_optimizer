Fix review: merge 3750a986fc7fe8a7edd8d160cd4f1651a6070adf

bus-nonce: 2f000d0c67da775ab159cb0f4efcbc49

First round. This signs the verdict published unsigned at `probe/pre-4814-3750a986-local` (4f836755e4cb), which names this same head, so there is no delta to review. The PR head was re-read as 3750a986fc7fe8a7edd8d160cd4f1651a6070adf before this was written.

## The earlier account

Five action pins move in three workflows: `github/codeql-action` 4.39.6 to 4.39.7 (three uses), `actions/create-github-app-token` 3.4.0 to 3.5.0, `actions/upload-pages-artifact` 5.0.0 to 5.0.1. It ran the dependency-bump contract on this pull request's own data with one thing planted per case, and the auto-merge decision. Its verdict was merge, with `gate` pending and two notes.

## What I checked

- The diff against the merge base is one Dependabot commit, signature verified by GitHub, changing those five `uses:` lines and nothing else.
- RESULT `git ls-remote --tags` upstream: v4.39.7 and v4 are 536ab0cf61cd, v3.5.0 is acaece7d8da1, v5.0.1 is 184611a94951; the old shas are v4.39.6, v3.4.0 and v5.0.0. None of the old shas remains in the tree at this head. I did not re-verify the upstream signatures.
- Upstream diffs (`ev/upstream.diff`): with a private key set, `create-github-app-token` takes the same `createAppAuth` call as before; without one it fails unless the job has `id-token: write`, which this job lacks. `upload-pages-artifact` changes only its inner upload pin in `action.yml`. I read `lib/`, not the built `dist/` bundle.
- The python CodeQL job's log at this head shows `init` and `analyze` run from 536ab0cf61cd; all three languages passed.
- RESULT contract controls with the program of main ed93672c0413 (`ev/controls/`): `clean` exit 0; `other_author`, `human_commit`, `codeowners_path`, `red_required` and `red_nonrequired` exit 1, each naming its planted reason. This matches the earlier results at main. I did not re-run the unsigned, missing-list, off-path and alert cases, nor the runs at #4886.
- RESULT `dependabot_merge.py`: patch and minor answer merge, major answers leave; all three paths are code-owned.
- RESULT `git merge-tree --write-tree` against main ed93672c0413: exit 0.
- VERSION, the manifest version, the notes, the claim files and the budgets are untouched. No production line changes, so no mutant or golden applies.

pending-ci: gate. By name, the latest `gate`, `pr-contract` and `tests / nightly-status` runs at this head are successes. Run 50915386773 still shows a red `gate` from 2026-12-21 that was never re-run; its log says run 50915388846 decides, and that run's later `gate` is green.

## Findings

- Note: automerge-not-starting: the newest 100 runs of the auto-merge workflow all conclude `startup_failure`, this head's 50915383172 included. The last success was 2026-12-01 and the file last changed on 2026-11-22, so this predates the pull request. The new `create-github-app-token` pin has therefore not been exercised, and this pull request will not arm itself. Cause not found.
  Carry: #3394
- Note: pins-not-run: the new `upload-sarif` and `upload-pages-artifact` pins were not run at this head.
  Carry: dismissed: read from the upstream tags and diff, and a failure there stops an upload and ships nothing

The inbox also held a second nonce for this head, 1fa250cf. This verdict answers only the one its brief names.

The three files are code-owned, so tvofi's approving review is still owed.
