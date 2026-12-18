# P-R11-79: an unowned open PR is a board line

**Problem (2026-11-18 inventory).** Several PRs had no seat, reviewer, fixer or train holding them:
- #3728 and #3708: a fixer pushed and CI went green, but no reviewer was fired.
- #3729: its blocked-stop question went unanswered.
- #3731 and #3737: red at head with no fixer.
- #3732 and #3736: review owed or stalled for up to 8 h.

Each did surface once as a board line (REVIEW OWED, REVIEW STALLED, RED-UNOWNED, blocked-stop, HEAD-MOVED). They then dropped out of view in one of two ways:
- The orchestrator wrote an OWED-ACK whose next action needed the rate-limited API, and no live waiter carried it.
- The board has no line for "head moved and is now green, but no reviewer is fired", so it never surfaced at all.

**Cause.** The board reports events, not ownership. Once a line is acked, nothing re-checks that a holder exists, and HEAD-MOVED is informational only.

**Prototype.** `r11/proto/pr_owner_check.sh`, wired into the local wake loop every 30 minutes. It wakes with `PR-UNOWNED #N` for any open PR that, in the last 2 h, has neither:
- a seat-ledger line naming it, nor
- a live train queue holding it.

**Proposal.** Fold an ownership invariant into the tracked tick or blind_spots:
- every open PR maps to exactly one live holder (a seat ref, a fired reviewer trigger, the train queue, or an owner gate);
- an OWED-ACK whose ttl expires without a holder re-raises the line;
- a HEAD-MOVED head that turns green with no reviewer fired raises REVIEW OWED in the same tick.

**Cost test.** One `gh pr list` call every 30 minutes, about 2 calls per hour. The 2026-11-18 inventory found 7 PRs idle 2 to 8 h, which is the latency this removes.
