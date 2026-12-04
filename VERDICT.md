Fix review: merge fcef194a435d05c40a555e79d12ec33f31acd370

bus-nonce: 9fb3b2b36788abbc28ad8ac9680c42dd
pending-ci: gate

## Round

Fifth review round of this PR (2d665d77, ce521dad, 72bb9faf, 4aef3af3, this head); a delta, not a re-cut. The packet's `## Review scope` reads `delta` over 4aef3af30d (verdict `blocked ... ci-red`, a red-only block with no code finding). The delta is one commit, fcef194a43, an automatic merge of main 4fc133a3e5 (carrying #4069) with no resolution: `review_carry.py 4aef3af30d fcef194a43` prints `CARRY` (`ev/review-carry.txt`). The PR's three-dot file set is unchanged and every file's changed lines are byte-identical at both heads (only hunk context moved); the `custom_components/` three-dot diff md5 is cd20c5c11a53d259977854425c598c29 at both. No production delta, so the review is not widened.

## Findings

- Note: carry-control: still open from the earlier rounds. The roster carry for R11-OUTSIDE-DHW-SHORT-CHARGE on `handoff/audit-r11-roster` 4453b6907e still says only that n2/r3 are unmeasured; its `resume.next_step` reads "design first, its first step the measurement", but the carry itself does not state the control as a precondition (measure a contributor's tank series before `TANK_RISE_C` or the close window moves). Carry: R11-OUTSIDE-DHW-SHORT-CHARGE
- Note: figure-stale: the body's `## Head` names fcef194a43 correctly in its first paragraph but its second still says `f6023b9f8 is this PR's head`, and `## Red checks` is read at 4aef3af30d, not this head (where `tests / mutation` is now green). Carry: dismissed: body paperwork, the head's code and checks are verified here

## Evidence

- RESULT previous block resolved: `tests / mutation` (job 144816915436) at this head prints `MUTATION TABLE PASSED`, with ten drawn sites in duty_ledger.py, pump_arbiter.py, sensor.py and supply_hold.py each killed (`ev/mutation-lane-tail.txt`); #4069 is on main.
- RESULT hand mutant at this head (detached worktree): `if row.get("faulted"):` -> `if False:` at `duty_ledger.py:184` gives `2 of 194 BLOCK DUTY CHECKS FAILED` (`ev/m-faulted.txt`); unmutated `ALL 194 BLOCK DUTY CHECKS PASSED` (`ev/m-base.txt`); tree restored.
- RESULT merge-tree: `git merge-tree --write-tree origin/main fcef194a43` at origin/main d81251b243 exits 0, stderr `LEDGER-MERGE: resolved tests/closures.json`, no MERGE-CLAIM marker (`ev/merge-tree.*`).
- RESULT VERSION, manifest and RELEASE_NOTES heading: untouched in the three-dot diff (0 of the three paths listed).
- RESULT reds outside owed-reds: `tests / nightly-ha (stable)` and `tests / nightly-status` fail at this head; neither is in `merge_train.py owed-reds`, so neither is answered nor a block. The first `gate` run (job 144824994073) failed only with `FAIL run(s) [47265159085] at this head are still being judged; their gate decides` (`ev/gate-tail.txt`).
- RESULT CI: `merge_train.py classify fcef194a43 --pr 4044` printed rc 3 `WAIT ... pending: gate red: none` from 05:27:37 to 05:57:40 UTC (`ev/classify.log`); `tests / coverage` was the last required lane still running. Every other required context at this head is green. Hence `pending-ci: gate`.
