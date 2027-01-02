Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-plan-one-date-d

Model: sonnet because the review names each wrong line, the wanted behaviour and the mutants that must die.
Decision: whether R13-PLAN-one-date is ready for its delta review.

Role: fixer (dev/governance/roles/fixer.md at origin/main).
- Start at 8d7ef269265ebc88de77dc1f2b4eafc6a78b18d5; push to refs/heads/handoff-wip/r13-plan-one-date-d. Findings with scripts: refs/heads/probe/pre-t-review-r13-plan-one-date (RESULT.md, check/). Papers: refs/heads/probe/pre-t-fix-r13-plan-one-date.
- Blocking 1: a merged group counts as work done when its pull request is merged, whatever follow-ups are open (`carries-open` included); the pace must not fall because a round leaves that stage. Check with round 13's own merges on refs/heads/handoff/audit-r13-roster and round 12's window.
- Blocking 2: the page names the share of each account that is left, from the same figure as the hours it charges; no sentence that contradicts them.
- Blocking 3: rows that kill the survivors of check/mut.py (14) and check/mut2.py (2), the 9-day window among them.
- Blocking 4: a merge that cannot be read is named and leaves no date.
- From the notes: print the date as a day with its measured error beside it (the error table of the review), not to the minute; `plan_audit.py` without a capacity file says so instead of an empty field.
- `tools/plan/replan.py --self-test`, plan_page's self-test, sweep_gantt, entities.py and doc_claims.py whole at the last head; selftest_wiring; no budget raised.
- Result: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-plan-one-date-d, first line INCOMPLETE until `Fix done: <40-hex>`; at most 30 lines; every note ends with a Carry to a live group or `dismissed: <reason>`. Commits: hpo-fixer, mail 70032254+tvofi@users.noreply.github.com.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-plan-one-date`