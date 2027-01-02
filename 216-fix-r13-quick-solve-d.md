Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-quick-solve-d

Model: sonnet because the review gives the condition it tried and names every sentence.
Decision: whether R13-QUICK-SOLVE is ready for its delta review and for the join on the solver chain.

Role: fixer (dev/governance/roles/fixer.md at origin/main).
- Start at c01280a39675ed21ef6779f4a7ec53c7522493d0; push to refs/heads/handoff-wip/r13-quick-solve-d. Findings with scripts: refs/heads/probe/pre-t-review-r13-quick-solve-final (RESULT.md, harness/). Papers: refs/heads/probe/pre-t-fix-r13-quick-solve.
- Blocking 1: a solve that failed or dropped a part is never `sure`, asked or not. A failing check first for both (a failed search, a budget that drops two parts).
- Blocking 2: the help text of `price_tiles_enabled` in strings.json and six translations (14 sentences) and the comment at const.py line 1392: a degree tile costs no solve of its own now.
- From the notes: a check that kills the four mutants which turn off what makes a quick solve quick (with hot water not every usual start, no hold schedule, one arm) or its sign whole (every search judged, not the first alone); take the empty `min_room_temperature` of the degree tiles away if nothing reads it, docs included; the sentence "At 5 % two sure answers were 0.6 and 0.9 K off" gets its houses and command or goes.
- Not now: the reviewer's general condition of 0.75 % and the 5 % limit. Name both with their figures as a carry to R13-WHAT-IF-PAGE, where the estimate is shown.
- The chain kernel + engine + speed is being joined at refs/heads/handoff-wip/r13-batch-chain and the solve record is in repair at refs/heads/handoff-wip/r13-solve-record-d; do not merge them in. In RESULT.md: what the join must keep, `valve_store.py` included.
- entities.py and doc_claims.py whole at the last head; features.py, features_plan.py; `tests/mutation_table.py --scope changed --max 0`; no budget raised.
- Result: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-quick-solve-d, first line INCOMPLETE until `Fix done: <40-hex>`; at most 30 lines; every note ends with a Carry to a live group or `dismissed: <reason>`. Commits: hpo-fixer, mail 70032254+tvofi@users.noreply.github.com.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-quick-solve`