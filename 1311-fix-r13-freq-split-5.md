Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-freq-split-5

Model: opus because critical: what it writes drives the compressor; batch 1 waits for it.
Decision: whether the five points of the second review hold, and the repair of those that do.

Role: fixer (dev/governance/roles/fixer.md at origin/main). Base: 22d6a213f683e595dd8dc0ce8a57decf6fd26566 (refs/heads/handoff-wip/r13-freq-split-4). The second review, with its scripts: refs/heads/probe/agy-review2-r13-freq-split-4 (VERDICT.md, repro_all.py).
- Judge each point first, by your own script at the base commit it was split from and at the head: F1 the watchdog sees no load while `barred` is set (32 Hz written, 80 Hz reported); F2 `reset()` keeps `last_due`, so a later space step writes an old hot-water figure; F4 `_duties()` leaves out cooling and cooling with hot water; F5 `_duties()` changes the live duty record; F7 the five writers run again each minute when the pump equals the step served but not the step. A point that does not hold is refused with the script that shows it, not repaired.
- Repair what holds, a failing test first for each, each proved by one mutant. Look once for the same kind of fault beside it: another state not cleared by `reset()`, another reader that changes what it reads.
- No limit of the pump is loosened; nothing is written that the base did not write, unless the group's design says so: name each such write.
- Push code to refs/heads/handoff-wip/r13-freq-split-5, and BODY.md with the new head. The scoped gate once, at the final head.
Report: a table point | holds or not | script | repair | test | mutant.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-freq-split`