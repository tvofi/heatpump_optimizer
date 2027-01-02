Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-help-page-e

Model: sonnet because the review names each false sentence, its function and the state that shows it.
Decision: whether the first step of R13-HELP-PAGE can merge for v12.2.

Role: fixer (dev/governance/roles/fixer.md at origin/main). Base: refs/heads/handoff-wip/r13-help-page fc2b9c5826e3a16818600dc91b0724d2dd68744d; push there, fast-forward. The review: refs/heads/probe/pre-t-review-r13-help-page-final RESULT.md; read it whole.
1. Close B1 (a and b), B2, B3 and B4 in help_checks.py, each with a failing check first that drives the review's own state. The general rule behind them: a row states as present only what a reading of this cycle shows; while updates fail it says since when it does not know. Apply that rule to every row, not to the named ones alone, and say in the result which others it changed.
2. Notes N1 to N4: close them where it is a text or a one-line cause; else a Carry.
3. The action's language: the six shipped codes only, anything else answers in English; a check with an unknown code and with a path-like text.
4. Merge origin/main as the review describes (features_surface.py, one `config_flow` claim naming both changes, closures.json). Re-record structure.py downward only. Licence box in BODY.md stays as the template has it, for the opener.
5. Then merge the new head into refs/heads/handoff-wip/r13-help-page-2, -3 and -4 in that order, so that the later steps stand on it.
6. Whole at the last head of step 1, each with exit code 0 and its count line: help_checks.py, features_surface.py, config_flow_steps.py, doc_claims.py, entities.py, structure.py, features.py; `tests/mutation_table.py --scope changed --max 0`; golden in drift mode.
- Result: RESULT.md (at most 25 lines), BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-help-page-e, first line INCOMPLETE until `Fix done: <40-hex>`; every note ends with a Carry to a live group or `dismissed: <reason>`. Commits: hpo-fixer, mail 70032254+tvofi@users.noreply.github.com.
- Normal effort: no helpers, nothing beyond this brief; long runs in the background and one wait for all of them. Push work in progress at every finished step. PROGRESS.log and heartbeat on your comms ref as the seat kit says.
- No pull request, no comment on GitHub, no push to plan/r13 or the roster, no attribution line, no machine path. Anything about security or access: one neutral line "a point for the lead" in the result and the text only in your inbox reply.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-help-page`