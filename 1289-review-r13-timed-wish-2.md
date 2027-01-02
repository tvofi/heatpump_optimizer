Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-timed-wish-2

Model: opus because it holds what a person asked the pump for and until when; four groups build on it, one on the critical path.
Decision: whether R13-TIMED-WISH may merge, and whether THERMOSTAT, PAUSE, HOT-WATER-WISH and ACTUATION may start on it.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), final. Head: refs/heads/handoff-wip/r13-timed-wish 398e8a0072990a190b066073cb9b76f2d8335a6f, six commits on #5822 (in main). Last review: the newest refs/heads/probe/pre-t-review-r13-timed-wish*, if there is one; then the delta since it and its notes n1 to n7, else the whole. Account: refs/heads/probe/pre-t-fix-r13-timed-wish; approved design: the newest refs/heads/design/r13-timed-wish*.
- Can a wish ever outlive its end, end early, or be lost: a restart, a reload, daylight saving, a clock set back, no price, a failing solver, a second wish over the first, going back to v12.0.0 and forward again? A plant of your own.
- Away that ends while no price covers now: does the house heat again within the hour in every kind of house?
- The same question is answered in one place only: name any second copy that is left.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-r13-timed-wish-2, first line INCOMPLETE until `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands. No push to the judged branch.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-timed-wish`