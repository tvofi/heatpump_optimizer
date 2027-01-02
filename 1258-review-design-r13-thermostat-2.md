Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-thermostat-2

Model: opus because this becomes the control a person touches every day; the zone actuation waits for it.
Decision: whether R13-THERMOSTAT may be built, and R13-PAUSE and R13-HOT-WATER-WISH after it.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main). Note: refs/heads/design/r13-thermostat at 5c97037d8dc695ea6ff88e72253416a14d84b5b4 or the head that holds it (design.md, spike/, measured/). The designer's account: refs/heads/probe/pre-t-design-r13-thermostat-2 RESULT.md. The owner's accepted card: `thermostat`, refs/heads/probe/pre-t-judge-r13-ideas CARDS.json. Earlier review: git ls-remote 'refs/heads/probe/pre-t-review-design-r13-thermostat*'.
- Run the prototype as a person would use it: warmer now, colder until tomorrow, off, back to the plan; from the phone, from an automation, two people at once; over a restart, away, a holiday, a changed clock. Does it always say what will happen and until when?
- Is the heat pump ever asked for more than its limits, or a room left cold, through a press?
- Null control: nobody presses anything, and after an update from v12.0.0: the same plans, calls and notices.
- He names five structure rows over after payments: is there a simpler shape that pays for itself? A raise is the last way out. Name what to cut.
- One water loop, where 22.5 for the house gives 26.3 in the living room: what does the person see, and is that honest?
- PAUSE and HOT-WATER-WISH as rows of the same thing: does the seam hold, so that one seat can build both after it?
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-design-r13-thermostat-2, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-thermostat`