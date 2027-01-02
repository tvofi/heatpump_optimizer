Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-design-r13-seam-objective

Model: opus because it judges what the solver is asked to minimise; on the critical path.
Decision: whether R13-SEAM-OBJECTIVE may be built.

Role: design reviewer (dev/governance/roles/design-review.md at origin/main). Design: refs/heads/design/r13-seam-objective 6f20c0ac05e157769dc6158b231d866d328569d4; its account, raw rows and decisions: refs/heads/probe/pre-t-design-r13-seam-objective. Earlier verdicts on this design, if any: refs/heads/probe/pre-t-review-design-r13-seam-objective*. The group's brief and carries: refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json.
Decided by the owner, not open: the day temperature pulls towards the wish (22 C now gives +0.24 K for 2.8 % more money).
- Attack first: commit 2 (the day temperature) over the setup matrix: does any home that has not set a day temperature, or has set its floor, plan otherwise? A null control of your own.
- Commit 4 (one reference house, REFERENCE_BASIS 7 to 8): is 0.00 on a flat price day true in kinds of house the note did not run? The hourly-price days that read up to 6.03 SEK from 0, and the three kinds of house that read further off than before: may it ship so, or what closes them?
- What was dropped (peak smoothing, second descent, four on/off plans, one descent rule, one judge of missed hot water): do the numbers carry each drop, given that the lived days before and after ran on two processor types and were stopped at 26 pairs?
- The open issues left open: is any of them closed by a simpler cure inside these four commits?
- Is there anything simpler with the same effect? Every special case, threshold and exception owes a general reason and a measured benefit.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-review-design-r13-seam-objective, first line INCOMPLETE until `Design review: approve <40-hex>` or `Design review: revise <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to the design, plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-seam-objective`