Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-quick-solve-e

Model: sonnet because the reviewer has written and tried the cure; the work is to apply it, with checks that bite.
Decision: whether R13-QUICK-SOLVE may go to its last review.

Role: fixer (dev/governance/roles/fixer.md at origin/main). Base: 122b46b233708db28ce200bb08a9b6e0fd4799f4 on refs/heads/handoff-wip/r13-quick-solve-d or the branch that holds it; push there, fast-forward. The review: refs/heads/probe/pre-t-review-r13-quick-solve-delta RESULT.md, its `cure.diff` and `parts.py`.
- One point: a descent lost to an error leaves the sign "sure". Count what an error took (`Work.lost`, both places that drop one, and `_commit_runs`' except) and read it in `_sure`. General: whatever takes a start away, budget or error, goes through the same count.
- Two checks, each red on 122b46b23370: one broken descent, and a broken commit of runs; both read False, asked or not.
- Null control: every unbroken answer and sign the same as the base over the reviewer's seven kinds; `parts.py` at both ends, wrong signs 40 before.
- entities.py, features.py, features_plan.py, guard_pins.py, doc_claims.py and structure.py whole at the head, exit code 0 and count line; the scoped gate (GATE_SCOPE=auto) once; `mutation_table.py --scope changed --max 0` with pins committed.
- BODY.md updated. If the cure does not fit as written, stop and say where.
- Result: RESULT.md (at most 25 lines) on refs/heads/probe/pre-t-fix-r13-quick-solve-e, first line INCOMPLETE until `Fix done: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Write each blocking point there the moment it stands.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-quick-solve`