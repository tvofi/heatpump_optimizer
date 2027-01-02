Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-tank-recovery-3
Model: opus because it judges a control rule and the physics of a tank estimate against the model.
Decision: whether `ae08b9aed9934a351fa8264578bcf7c3612053a9` may be opened as a pull request and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), from a detached worktree at that commit. You wrote none of it.

- The change: repair of issue #4749, branch `refs/heads/handoff-wip/r13-tank-recovery-2`, on top of `65651c194e`.
- The builder's result: `refs/heads/probe/pre-t-fix-r13-tank-recovery-2` (`30e8a7b615`).
- The first review: `refs/heads/probe/pre-t-review-r13-tank-recovery` (`2e94f04bba`), `blocked, class-open`: a uniform combi store still came back lukewarm, because the reheat estimate left the heat into the store's heating part out.

Review the delta `65651c194e..ae08b9aed9` in full and answer each point of the first review: closed or open, with your own run. Then look at these:
1. The builder did not call `dhw_added_power_kw`, against the brief's words, and says why. Is `charge_below_kw` right for every store kind and emitter in the setup matrix, and does the estimate stay on the safe side of the stepped tank? Run your own houses, not the builder's.
2. The signal now holds until the return while the stated return is unchanged. Try: the return moved earlier, later, cleared, and to the past; a restart in the middle; the holiday ended by hand; a pump that is offline during the reheat. Does it ever hold the pump on after the need is gone?
3. Starts of the pump: compare with main over the cases of the first review and at least four of your own. More starts than main need a reason.
4. Null control: a house with no holiday and no away period plans the same as main.
5. Merge the commit with `origin/main` and run the tests that the diff selects there.

`RESULT.md`: first line `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex> <class>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `tank`