Fix review: merge f6023b9f8032859564b618c4c8de8648f91ed6e8

bus-nonce: 1b4cf8fe928edd1ee832c011fb8275f0
pending-ci: gate

## Findings

- Note: carry-control: the prior verdict's note (raised at 2d665d77 and again at ce521dad) is still unresolved. The roster carry to R11-OUTSIDE-DHW-SHORT-CHARGE on `handoff/audit-r11-roster` (read at 402e95ee18) still says only that n2/r3 are unmeasured. It does not state the control as a precondition: measure a contributor's tank series before `TANK_RISE_C` or the close window moves. This is paperwork, so it does not block. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE

## Evidence

- Round: the third round on this PR (2d665d77, ce521dad, now f6023b9f). It is a delta round, per the dispatch and the packet's `Review scope: delta`, over `git diff ce521dad f6023b9f`. That diff touches only `tests/replay.py` (+4/-2, the `not_frozen:record_held` control and its comment). It touches no production line, so the scope does not widen (step 12).
- Contract: `git diff <merge-base>...origin/main -- dev/governance/roles/` touches only `fixer.md`, so `fix-review.md` is current.
- Head: f6023b9f8032859564b618c4c8de8648f91ed6e8 (`ev/HEAD.txt`) is the live PR head (`ev/pr-body.txt` line 1) and matches the body's `## Head`. `git merge-tree --write-tree origin/main f6023b9f` exited 0 with tree e0ebdd81ca. The ledger driver resolved `tests/closures.json` and the D6 claims files (`ev/merge-tree.txt`).
- Prior block resolved (test-gap, R2): the control's bad arm now holds the row at cycle 1 (keys `a a b c d`) before the stuck turn-over at cycle 4. Each mutant was applied alone to line 409 of a detached worktree at the head, then restored. Driver: `ev/mut.sh` with `ev/ctl.py`; output in `ev/mutants.txt`.
  - Unmutated: `controls 44 failed 0` (`ev/controls-head.txt`).
  - R1 `or k in same` dropped: `controls 44 failed 1 ['control:not_frozen:record_held']`, killed.
  - R2 `or k in same` -> `or same`: `controls 44 failed 1 ['control:not_frozen:record_held']`, killed. It survived at ce521dad.
  - These match the body's `## Figures` replay line.
- Prior note resolved (root-cause-unanswered, `tests / mutation` budget overrun): the body's `## Red checks` now answers it. It gives the cause (`drive_pool`'s forecast with the 440 s `env_drift.py` baseline), process state, and a recorded refusal naming `tests/mutation_table.py`'s owners. The same red recurs at this head (job 144542759852): `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 10 not started for --budget-minutes` (`ev/mutation-lane-tail.txt`). It has the same cause, and the delta is one test file. That answer covers it, and step 11 checks that an answer exists, not the answer itself.
- Prior note resolved (figure-stale): the body now quotes `ALL 194 BLOCK DUTY CHECKS PASSED` at ce521dad and at this head, and dates the 184/185 figures to their older heads.
- Not re-run: `env_drift.py --all` and the VERSION/manifest/notes check, because the delta touches none of those files. CI's heavy runs are cited, not re-run.
- Owed reds: `merge_train.py owed-reds` is in `ev/owed-reds.txt`. The live check runs are in `ev/check-runs.txt`. `tests / nightly-ha (stable)` and `tests / nightly-status` are red but not in the set.
- CI: `merge_train.py classify f6023b9f --pr 4044` was polled every 75 s from 20:02 to 20:29 UTC. Every run printed `WAIT f6023b9f8032859564b618c4c8de8648f91ed6e8 pending: gate red: none` (rc 3; `ev/classify-poll.txt`). The review is otherwise complete, so this verdict is returned with `pending-ci`. The relay holds it until classify reads GREEN at this head.
- Packet: rendered here (`review_packet.py render`). Advisories: required-wait and introduced-red (instrument-self-tests still running at render). No refusals. The packet's `## Finder's harness: none named` stands as it did in earlier rounds; this delta round does not reopen it.
