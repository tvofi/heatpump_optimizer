Fix review: merge ad08695a52ad734be61ac6a49730536cdd586ce5

bus-nonce: da844dc0e02869a43aef0bb8c6929e03
pending-ci: gate

## Scope

Round 2, a delta round over the reviewed head `b0eb2ecaa6905e25008c2b849ab5a9005445b3f4` (packet `## Review scope: delta`). The delta is one merge commit `ad08695a` (parents `b0eb2eca`, `dc0facba` = origin/main at review). `review_carry.py b0eb2eca ad08695a` prints `CARRY` (0 of 1 branch-only commits are non-merge). The previous verdict was `blocked ... ci-red` (a red does not carry), so this round re-reads the live required checks at this head.

## Findings

- None. The previous verdict's only block (ci-red: two stale `gate` deferrals at `b0eb2eca`) has no successor at this head: classify reads `red: none`. Carry: dismissed: resolved at this head, subject to the pending-ci line

## Evidence

- Merge resolution: `git merge-tree --write-tree b0eb2eca dc0facba` gives tree `d5baa1ea`, which is exactly `ad08695a^{tree}`, so the merge commit carries no hand resolution (`ev/merge_resolution.txt` is empty past the stat of the branch's own diff). The branch's own three-dot diff still covers the same six paths, none under `custom_components/` (`ev/branch_paths.txt`), so step 12 does not widen the review.
- `git merge-tree --write-tree origin/main ad08695a` (origin/main `dc0facba`): rc 0, clean (`ev/mergetree.out`, `ev/mergetree.err`).
- The three-dot diff does not touch `VERSION`, the manifest or `RELEASE_NOTES.md` (0 diff lines).
- R11 vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`). No production line is changed, so step 1 owes no mutant.
- PR head read by REST is `ad08695a52ad734be61ac6a49730536cdd586ce5`, open (`ev/HEAD.txt`).
- Live checks at the last read (14:08:58Z): 1 completed/neutral, 8 completed/skipped, 7 completed/success, 14 queued/null, no failure. Classify read `WAIT ... pending: gate red: none` from 13:40:20Z through the last poll. Files: `ev/checkruns.txt`. Owed-reds set: `ev/owed_reds.txt`. Classify polls: `ev/classify_poll.txt`. None of them showed a red at any poll.
- Not re-derived this round: the body's fold-timing figures and stress ratio, the same as in round 1. figure_lint at the head: `FIGURES: 12 resolved, 0 not verified, 0 refused`. carry_audit at the head: `4 routed, 0 unrouted`.
- review_packet render refused `head-ready` only because GraphQL is unavailable from this seat. The head was read by REST instead.
- Seat comms: `seat_comms.sh` init, heartbeat and ckpt ran.
