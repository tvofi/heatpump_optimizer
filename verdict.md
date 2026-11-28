Fix review: merge 16a7985938675d52ed51d9ba28d9ad8a60c90d5f

bus-nonce: 04090ac61bb83cfacbcbaf0a8dfb5b25
pending-ci: gate

## Findings

- The re-record does not restore the freeze on current main. #3883 (b0a4ae22de, merged 20:14 after #3940) adds 291 and deletes 8 lines in `tests/features.py`. That puts main at 105273 lines against a manifest of 104695. The merge result of this head with that main reads 105273 against 104990 and `features_freeze.py --check` refuses, rc=1. This is the race the body's own root-cause candidate predicts, recurring. This time the 283 lines are growth after the freeze landed, so a raise of `lines` is not the only route. Moving #3883's tests to a seam script is the payment the freeze names. The train re-proves this PR on current main and will refuse it there, so the re-cut (re-record to the merge result, or the move) and the cheaper detector are owed by this hotfix and its root-cause seat. Carry: R11-HOTFIX-MAIN-FAST | dismissed: re-cut owed at the train, which refuses on main b0a4ae22de
- Note: stale-figure: the body names the red lane `tests / fast (3.14, 1/4)`, on main a59a1b0d9a's run. This head's lanes are `1/3`..`3/3`. This is paperwork, not a block. Carry: dismissed: evidence, not a finding

## Evidence

- Round: first (review scope full, no prior reviewed head).
- Head reviewed: 16a7985938675d52ed51d9ba28d9ad8a60c90d5f (body's head; authored code head 4f6d53ba25, plus the delivery-row commit). Diff `git diff a59a1b0d9a...16a7985938` is two files: `tests/features_frozen_budgets.json` `lines` 104695 -> 104990, and `dev/programme/delivery/3946.md`.
- RESULT figures re-derived with `git show <ref>:tests/features.py | wc -l`: 98541868ad^1 104695, 98541868ad (#3925) 104825 (+130), ac9045c223 (#3934) 104990 (+165), a59a1b0d9a 104990, head 104990. Each figure the body states matches (ev/checks.txt).
- RESULT freeze at head: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc=0.
- RESULT mutation: the manifest reverted to the base 104695 prints `REFUSED (1 refusal(s))`, rc=1. The body's M1 (104989) reproduces with rc=1. Restored, the check holds again (ev/mutation.txt).
- RESULT conflict check: `git merge-tree --write-tree origin/main 16a7985938` with main at b0a4ae22de exits 0 (tree 5ddb7d6274). The head is behind main and merges cleanly.
- RESULT merge result: at the merge with main b0a4ae22de the freeze still refuses: `tests/features.py has 105273 lines, above the 104990 ... records`, rc=1 (ev/mutation.txt). Main's own manifest still reads 104695, so main is red with or without this PR. See Findings.
- Step 5: `VERSION`, the manifest version and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Step 14, the raise: the 295 lines were on main before #3940 merged, and the payments tried are listed. A move to seam scripts needs a Linux closure derivation and a `ci_budgets` raise, so it is not a hotfix-sized payment. I found no cheaper payment for these 295 lines. `spans` and `seam_pins` are byte-identical. Architecture score dS +0.0000 is quoted from the body, not re-run. `budget-raise-gate` reads success at this head (mandate 6893738184, scope `all`).
- No finder's harness is named. The hotfix's harness is the failing check itself (`features_freeze.py --check`, run by `tests/entities.py`), and I re-ran it at both ends.
- CI: see the classify line below.
- CI: `merge_train.py classify 16a7985938675d52ed51d9ba28d9ad8a60c90d5f --pr 3946` read WAIT for about 30 minutes, last line: `WAIT 16a7985938675d52ed51d9ba28d9ad8a60c90d5f pending: gate red: none` (ev/classify.log). The packet's digest showed `gate` concluded failure. Classify decides, and it reads pending. `tests / nightly-status` is red and is not in the owed-reds set, so it gets no answer.
