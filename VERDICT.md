Fix review: blocked 9ab27f2811c6583b720d4123699ab76c9cb8b488 ci-red: gate red at this head via pr-contract on tests nightly-status; the diff itself is clean

bus-nonce: 96aef2ff060b657feed84239970ff2b9

## Block

`merge_train.py classify 9ab27f2811c6583b720d4123699ab76c9cb8b488 --pr 4780` prints `RED 9ab27f2811c6583b720d4123699ab76c9cb8b488 pending: none red: gate` (rc 1), so this head cannot get a merge verdict (C8). `gate` fails only on `FAIL pr-contract / pr-contract: failure`. pr-contract's one ERROR is `check(s) are red at this Dependabot head (tests / nightly-status)`, and `tests / nightly-status` is outside the owed-reds set. Nothing in the code, tests or harness is wrong. Re-dispatch once the gate is green at this head (nightly-status green on main, then pr-contract re-run).

## Evidence

- RESULT diff: tests/pwlane/package.json and package-lock.json only, playwright and playwright-core go from 1.65.2 to 1.66.0 (ev/diff-stat.txt).
- RESULT integrity: both lockfile sha512 values equal the npm registry's dist.integrity for 1.66.0 (ev/registry-integrity.txt).
- RESULT browser lane: `tests / browser` passed at this head. It installed Chrome for Testing 160.0.8195.19, the 1.66.0 build, and printed `ALL BROWSER CHECKS PASSED` (ev/browser-lane.txt).
- RESULT mutation (step 1): no production line in the diff, so no mutant exists. A version bump has no fix line to delete, so this proves nothing either way.
- RESULT steps 2, 3, 6, 9: no finder's harness, null control or class is named. This is a Dependabot dependency bump with no finding behind it, a one-seam change.
- RESULT step 4/5: VERSION, the manifest, RELEASE_NOTES.md, tests/golden and the claim files are untouched (ev/version-claims-untouched.txt).
- RESULT step 13: `git merge-tree --write-tree origin/main 9ab27f2811c6583b720d4123699ab76c9cb8b488` exit 0, no conflict (ev/merge-tree.txt).
- RESULT step 11: `pr-contract / pr-contract` (owed) is answered in the body's `## Red checks`. The answer matches the job log (ev/pr-contract-error.txt). `tests / nightly-status` is not owed (ev/owed-reds.txt).
- RESULT review_packet refused `head-ready` only because GraphQL is unavailable here. Live checks were re-read over REST (ev/check-runs.tsv).
- Round: first.
