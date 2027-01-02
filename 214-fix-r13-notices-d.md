Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-notices-d

Model: sonnet because both repairs were tried by the review and the other windows are named line by line.
Decision: whether R13 group branch refs/heads/handoff-wip/r13-notices is ready for its delta review.

Role: fixer (dev/governance/roles/fixer.md at origin/main).
- Start at e93b801c1f6c0179132ef61c90f14cd5a2c4ff23 (the reviewed head; if the branch name given stands elsewhere, find it with git ls-remote origin 'refs/heads/handoff-wip/*' and go by this commit). Push to refs/heads/handoff-wip/r13-notices-d.
- The findings: RESULT.md, harnesses and tables on refs/heads/probe/pre-t-review-r13-notices-final. Read it whole. The group's papers: refs/heads/probe/pre-t-fix-r13-notices (BODY.md, TITLE.txt).
- B1 and B2: as the review tried them, each with a failing check first (an unread store; a clock set back 3 h during a fault hold, whole cycles: 0 writes, notice up, ignored stays ignored).
- The five further windows of the same kind (pump_arbiter.py:1596 and :1398, coordinator.py:7712, disinfection.py:238, legionella.py:550 and :742): repair them by the one rule this branch already uses for elapsed time, not one by one. One that cannot be repaired here: its figure in the body with a Carry to a live group.
- R13-MESSAGE-PATH stands on your old head and is in review: keep its interface (`issues.set_issue`, `issues.up_now`) unchanged and say in RESULT.md what it must merge.
- By tvofi's rule of 24 December no kind of heating system may be worse off than in v12.0.0, in warmth, money or compressor starts. Null control: where nothing should move, commands and stored data to the byte.
- If origin/main has tools/ci/seats.py in your tree, commit under the name `python3 -I tools/ci/seats.py name hpo-fixer` prints, else hpo-fixer; mail 70032254+tvofi@users.noreply.github.com.
- Gate by dev/governance/rules/gate-scoping.md; entities.py and doc_claims.py whole at the last head; `tests/mutation_table.py --scope changed --max 0`; no budget raised beyond what is named here.
- Result: RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-notices-d, first line INCOMPLETE until `Fix done: <40-hex>`; at most 40 lines: each finding with the figures before and after, what is not met first. Every note ends with a Carry to a live group or `dismissed: <reason>`.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step, with a STATE.md on the result ref. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply, never in a pushed file.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-notices`