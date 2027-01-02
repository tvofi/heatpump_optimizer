Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-1-2

Model: opus because a fault here lets a red change reach main unseen.
Decision: whether the two first parts of R13-OWNER-CI-TIME may merge.

Role: fix reviewer (dev/governance/roles/fix-review.md at origin/main), from detached worktrees.
- Part 1: refs/heads/handoff-wip/r13-ci-time-1 430714481c99de2eef2e303b38a328775a0bb54e. Part 2, on top: refs/heads/handoff-wip/r13-ci-time-2 9405a4779625f7da7a8100054624f0259c69d13e. Design and its review: refs/heads/probe/pre-t-review-design-r13-ci-time.
- The question above all others: does every check that ran before still run, as often, over the same code, and does its red still redden `gate`? Derive both job and step sets from the workflow files of the base and the head yourself, with conditions and needs, and lay them side by side.
- Plant faults by hand: a test block that no shard takes; one that two take; a shard killed, missing, late, or re-run alone; a coverage file missing, empty, or from another head; a new test script nobody has measured; a recorded time that is absurd. Each must end red or run in full, never green and short.
- Coverage: the builder says the new monitor loses no line (repeat runs of `entities` miss one line of optimizer.py under the old one too). Check it with one script of your own choice, old monitor and new, three runs each.
- Shard balance: what happens when a script doubles in length, and who notices?
- Both parts are judged apart: part 1 may merge without part 2.
- Result: RESULT.md (at most 30 lines) on refs/heads/probe/pre-t-review-r13-ci-time-1-2, first line INCOMPLETE until both verdicts stand, then `Fix review: merge <40-hex>` or `Fix review: request-changes <40-hex>`, one line per part; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the handoff branches, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-ci-time`