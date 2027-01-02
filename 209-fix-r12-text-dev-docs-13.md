Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-text-dev-docs-13

Model: sonnet because each of the 101 units is judged already and the tree answers whether a sentence is true.
Decision: whether R12-TEXT-dev-docs may open as pull requests after v12.0.1.

You are the fixer (dev/governance/roles/fixer.md at main) of R12-TEXT-dev-docs in tvofi/heatpump_optimizer: the development record states the tree. Its entry (brief, sixteen issues, carries): refs/heads/plan/r13, dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json, and the live roster refs/heads/handoff/audit-r13-roster. No product group touches these files.
- Re-read each judged unit at origin/main first: a sentence that is true by now is left alone and named. A false one is corrected to what the tree says, shortest true form; a number the tree answers becomes the command that prints it (dev/governance/rules/writing-for-agents.md, brief-citations.md).
- Dead and stale policy documents go with it (the owner's order of 25 December: the list first; the history of past rounds is not dead and is archived, never deleted): write the list with a reason per file into RESULT.md and delete nothing in this pass.
- Policy texts (CLAUDE.md, dev/governance/**) are changed by R13-POLICY-standin, R13-SEVERITY-TEXT and R13-BUG-CAUSE now (refs/heads/handoff-wip/r13-policy-standin, r13-severity-text, r13-bug-cause-review): take no line they touch.
- Work in batches by folder, one commit each, so that each can open alone. Checks: policy_lint, brief_lint, rules_sync --check, tests/doc_claims.py, tests/entities.py, prepr scoped; text_ledger.py for the units.
- Code on refs/heads/handoff-wip/r13-text-dev-docs; RESULT.md, BODY.md, TITLE.txt, STATE.md on refs/heads/probe/pre-t-fix-r12-text-dev-docs-13, first line INCOMPLETE until `Fix done: <40-hex>`. No pull request, no comment on GitHub, no attribution line, no machine path, no opinion on anything but code and text.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


HELPERS (binding): start no Sonnet, Opus or Fable helper; Haiku helpers only, for lists and look-ups. Judgement, and reading a text area whole, stay yours. If the work does not fit, say so in RESULT.md, never thin it out.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-text-dev-docs-13`