Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-freq-split-4

Model: opus because it decides what frequency a pump gets while it is in another duty than planned; the step pass on the critical path stands on it.
Decision: whether R13-FIX-FREQ-SPLIT goes to its last delta review.

Role: fixer (dev/governance/roles/fixer.md at origin/main). Base: refs/heads/handoff-wip/r13-freq-split-ready 98087544f159dd2c67c1c4a111988d847ce74039; push there, fast-forward. The review: refs/heads/probe/pre-t-review-r13-freq-split-3 RESULT.md, with c.py, a.py, d.py and e.py beside it.
1. His blocker: the frequency kept for the other duty is bounded by nothing but the entity's range. Bound it by what the cap of the step now running allows, let it go at Off, and give it an age: say which limit you chose and why. Prefer the simplest rule that settles c.py, a.py and d.py together; if sending nothing in the other duty is as good in his minutes table, that is simpler still. Failing check first, with a cap in it; mutation proof.
2. README.md, "Inverter frequency": one sentence, so that what the advisor shows and what control writes agree with the code.
- His item 4's table (late 1, 3, 6, 12, 17, 29 minutes) and item 6's houses at both ends: no row worse than at 98087544f159 without a word on why. The null control of his last paragraph again.
- Name in RESULT.md, for the joins with the write door and the hold ledger, which lines of his item 7 your change moves.
- entities.py, features.py, features_actuation.py, features_cycle.py, doc_claims.py and structure.py whole at the last head, exit code 0 and count line; BODY.md and TITLE.txt brought up to date.
- Result: RESULT.md (at most 20 lines) on refs/heads/probe/pre-t-fix-r13-freq-split-4, first line INCOMPLETE until `Fix done: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; independent long runs side by side in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-freq-split`