Fix review: merge 72bb9fafd09dca7157bf4b197ea96a564effa565

bus-nonce: c85deb6eb3cdcd2a12c9020160451914
pending-ci: gate

## Round

Fix-review round over a reviewed head (the prior verdict was at ce521dadad1b460a0c1980a0802fa482e9c245d7). Scope is `delta`, from the review packet's `## Review scope` line. `review_carry.py ce521dad 72bb9faf` prints `FRESH-REVIEW` because the branch's own commit 86cbdf9f5 changes `tests/replay.py`. The two merges, f6023b9f8 and 72bb9fafd, bring main in. In 72bb9fafd only the ledger driver resolved anything (`LEDGER-MERGE: resolved` on structure_budgets.json, closures.json and the D6 claims pair). The diff is a test change only, so the review is not widened: the PR's three-dot `custom_components/` diff is byte-identical at both heads.

## Findings

- Note: carry-control: the prior verdict's note is still unresolved at this head. The roster carry for R11-OUTSIDE-DHW-SHORT-CHARGE on `handoff/audit-r11-roster` (the group's `carry` in `dev/programme/rosters/wave-r11-groups.json`) still says only that n2/r3 are unmeasured. It does not state the control as a precondition: measure a contributor's tank series before `TANK_RISE_C` or the close window moves. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE

## Evidence

- RESULT prior block resolved: the previous verdict blocked on `control:not_frozen:record_held` surviving mutant R2 (`or k in same` -> `or same` in `frozen_offenders`). At this head, 86cbdf9f5 gives the bad arm's record key a hold at cycle 1 (`["a","a","b","c","d"]`). I re-ran the control: unmutated it reads `True` (bad flags cycle 4, good is empty). Under R2 it reads `False` (bad=[]), so the mutant is KILLED. Under R2 with the pre-86cbdf9f5 arm it reads `True`, so R2 survives there, which reproduces the prior block and serves as the null control. See `ev/mutant-R2.txt`.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 72bb9faf` exits 0, with no conflict and no MERGE-CLAIM marker (`ev/merge-tree.stderr.txt`).
- RESULT VERSION, manifest and RELEASE_NOTES: untouched in the three-dot diff.
- RESULT prior notes: the `figure-stale` note is resolved. The body now quotes `ALL 194 BLOCK DUTY CHECKS PASSED` and dates the 184/185 figures to their older heads. The `root-cause-unanswered` note on `tests / mutation` is resolved: the body's `## Red checks` names the budget-overrun red (`MUTATION TABLE REFUSED -- nothing was measured ... 10 not started for --budget-minutes`). It records it as a refusal with its cause in `drive_pool`'s admission forecast and the 440 s `env_drift.py` baseline.
- RESULT owed red at this head: `tests / mutation` (job 144644461957) is red again with the same budget overrun: 10 NOT RUN sites in duty_ledger.py, sensor.py, pump_arbiter.py and supply_hold.py, and nothing measured (`ev/mutation-lane-tail.txt`). This head adds no production line. The body's `## Red checks` answer for this cause holds for it unchanged, though it cites the ce521dad job.
- RESULT reds outside `owed-reds`: `tests / nightly-ha (stable)` and `tests / nightly-status` are red. Neither is in the `merge_train.py owed-reds` set (coverage-ratchet, fast (3.14), mutation, typing, validate-hacs), so neither is answered here.
- RESULT CI: `merge_train.py classify 72bb9faf --pr 4044` returned rc 3 every minute from 22:55:17 to 23:24:04 UTC, last printing `WAIT 72bb9fafd09dca7157bf4b197ea96a564effa565 pending: gate red: none` (`ev/classify.log`). The wait stopped after about 30 minutes with the review complete, hence the `pending-ci` line. `tests / mutation-autofix` was queued at this head. A bot commit from it would move the head and make this verdict a carry question (`review_carry.py`).
- RESULT round: this is the third review round of this PR known to me (2d665d77, ce521dad, this head), so no re-cut is owed yet.
