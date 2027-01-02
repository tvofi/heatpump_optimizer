Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-power-loop

Model: opus because it changes when the pump is allowed to draw power, and feeds the critical path.
Decision: whether R13-SEAM-POWER-LOOP can go to its final review when the write door is on main.

Role: fixer (dev/governance/roles/fixer.md at origin/main), stacked prework. The group's brief and carries: roster ref refs/heads/handoff/audit-r13-roster, dev/programme/rosters/wave-r13-groups.json.
- Design, approved: design/r13-power-loop f118441ebad459581172ae2176ff6c3877ecd286; its review with the notes for the builder: refs/heads/probe/pre-t-review-design-r13-power-loop-3 RESULT.md.
- Base: handoff-wip/r13-write-door-2 3e772162f00ff0c5e3f61dc82ac08fd121884f4a (still in repair: merge its later head before your handoff). Push to refs/heads/handoff-wip/r13-power-loop.
- First a failing test for "slow solves ask above the level", red on the base. Then the design's steps in its order.
- coordinator.py and pump_arbiter.py are also changed by handoff-wip/r13-seam-hold-ledger: keep your edits there few, name each place in STATE.md, and merge that branch's head before the handoff.
- Null control: a house with no power limit plans and writes the same to the byte. The finders' harnesses of the group's issues at both ends.
- tests/features_actuation.py and tests/features_inputs.py whole as well.
- entities.py, features.py, doc_claims.py, structure.py whole at the last head, each with exit code 0 and its count line; `tests/mutation_table.py --scope changed --max 0`; architecture score before and after; no budget raised. BODY.md, TITLE.txt, STATE.md beside RESULT.md.
- Result: RESULT.md (at most 30 lines) on refs/heads/probe/pre-t-fix-r13-power-loop, first line INCOMPLETE until `Fix done: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Commits: hpo-fixer, mail 70032254+tvofi@users.noreply.github.com.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-power-loop`