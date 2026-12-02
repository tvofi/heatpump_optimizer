Fix review: merge 37b30d5df7df2193e38c751f5170b9e8649337d5

bus-nonce: rev4029-1796243144
pending-ci: gate

## Summary

Round 1, full review of PR #4029 at head 37b30d5df7df2193e38c751f5170b9e8649337d5 (merge base 5b5d86ff38, which is origin/main). The PR is R11-CARRY-MERGE-TRAIN part 1, carries 0-4. Every mutant the body names is killed. I added five more mutants, and four of those are killed too. The one survivor is effect-equivalent (see Findings). Both budget_share figures reproduce exactly. The head merges cleanly with origin/main. The only red, governance / policy-docs, is inherited from main and reproduces line for line at origin/main.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 37b30d5df7` exits 0 with origin/main at 5b5d86ff38, so there is no conflict (ev/merge-tree.txt).
- RESULT versions: VERSION, manifest.json, RELEASE_NOTES.md, tests/golden and tests/structure_budgets.json are untouched in the three-dot diff. No claim file moves and no fixture moves, so step 4 has nothing to compare.
- RESULT roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT self-tests at head (ev/selftests_head.txt): gate.py 142 checks, 0 failed. merge_throughput.py ok. orchestrator_tick.py 398 checks, 0 failed. merge_train.py 859 checks, 0 failed. These match the body.
- RESULT mutation proof (ev/mutants.log, driver ev/mut_driver.py, run in a detached worktree at the head): each line gives the mutant, then the check that failed or the failure count.
  - A-raise: 1 of 859 failed.
  - A-measured: 2 of 859 failed.
  - A-reach: 1 of 859 failed.
  - A-mergeNone (my own; deletes the merge_tree guard): 1 of 859 failed.
  - B-filter: `kept = red`; FAIL carry 9 one_pr state line.
  - B-busy (my own; `busy = run`): FAIL carry 9 one_pr state line.
  - C-time: `if False:`; 2 of 142 failed.
  - C-ge: `>=` becomes `>`; 1 of 142 failed.
  - C-always (my own; `if True:`): the self-test crashes (KeyError started_at on fixtures without the field), so the mutant is killed.
  - D-serial: FAIL forced-serial null.
  - D-gain: FAIL positive control.
  - D-parity: 2 FAILs.
  - D-re (my own; unanchored TRAIN_SERIAL_RE): FAIL "TRAIN_SERIAL_RE reads admit's and build's serial lines" (got {5, 6, 7}).
  - A-conflict (my own; drops `m[1]` from structure_measured): SURVIVED, 0 of 859 failed. See Findings.
- RESULT figures re-derived at this head:
  - `budget_share.py . v10.0.0 95e30c6d40` prints 302 / 180 / 18 / 10, the same ten PRs the body lists (ev/budget_share_head.txt).
  - At the design base 6aee1e5b92 it prints 301 / 179 / 17 / 9 (ev/budget_share_designbase.txt).
  - `budget_share.py --self-test`: ok over 5 planted rows. `refresh_covering_reruns.py --self-test`: ok.
  - `archscore/score.py --diff 95e30c6d40`: `Architecture score: dS +0.0000 NULL`.
- RESULT not re-derived: the carry 2 count `refresh re-runs: covering=4 stale=299 gate-unread=0` (refresh_covering_reruns.py over 869 runs and 1247 logs). My run of the harness produced no output in about 40 min and I stopped it. The figure only sets carry 2's build condition, which is above zero; the code it gates is mutation-proven above. See Notes.
- RESULT finder's harness (step 2): the packet names none. budget_share.py and refresh_covering_reruns.py are the fixer's builds. Both are committed, disclosed as the fixer's, and classified INERT in tests/closures.json.
- RESULT class (step 6): the body names no enumeration rule.
  - Carry 3 is, by the approved design, the one budget file tests/structure_budgets.json. I checked `closure.unit_of` over all 11 tracked `*_budgets.json` files. Each maps to its own unit, so the measured set admits no other budget file. This is a one-seam class by design, not compliance read from an absence.
  - Carry 2 is the one `refresh` site. The sweep and bot dispatches are carry 4, which waits on the pending owner ruling.
- RESULT step 16: no actuator path. The diff touches no custom_components/ file.
- RESULT forward-carry (step 10): Carry 4 is a pending owner ruling, and Carry 9 is part 2 of the split the approved design names. Both `fixer.md` own-group exceptions apply. The packet's carry_audit reports 3 routed, 0 unrouted.
- RESULT CI: `merge_train.py classify 37b30d5df7 --pr 4029` printed `WAIT 37b30d5df7df2193e38c751f5170b9e8649337d5 pending: gate red: none` on every poll from 20:33 to 21:12 UTC (ev/classify.log). The review is complete, so the verdict carries `pending-ci: gate`.

## Red checks

- governance / policy-docs (in the owed-reds set): `FAIL target nonproduction_merges 453 <= 430 + band 5`. The body answers it as inherited from main, with prepr.sh as the detector that already predicted it. I re-ran `machinery_ratchet.py --check` in a checkout of origin/main 5b5d86ff38 itself, and it prints the identical FAIL line (ev/policy-docs-inherited.txt). The answer holds.

## Findings

- Residual: surviving mutant A-conflict: dropping `m[1]` from `Train.structure_measured`'s guard leaves all 859 merge_train checks green. The mutant is effect-equivalent. `build` starts from `last = base` and routes any entry whose merge onto the base conflicts as `serial: conflict onto <base>`, so the head still lands serial; only the log reason differs. No self-test drives a structure-only head that conflicts with main. Carry: dismissed: effect-equivalent mutant (build routes a base-conflicting head serial)

## Notes

- Note: body-stale: the PR title and dev/programme/delivery/4029.md name group R11-CARRY-TICK-OWED, but the body and branch fix/r11-carry-merge-train are R11-CARRY-MERGE-TRAIN part 1 of 3. The working-tree roster's R11-CARRY-MERGE-TRAIN entry names no parts; the split comes from the design note the body cites.
- Note: figure-unverified: the carry 2 figure covering=4 (refresh_covering_reruns.py) was not re-derived in this seat; see Evidence.
