Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-stateless-docs-p1-platform-rules

Model: sonnet because the rule and its check are given.
Decision: whether anything beyond today's generator is needed.

tvofi/heatpump_optimizer. Post your comms INIT line first. `git fetch --unshallow --tags origin`; work from main's tip on a branch of your own.
tvofi, 25 December, verbatim: "Changed my mind on the cursor rules, they stay. Both antigravity's and cursors general rules should be generated mechanically from the canonical Claude rules, and only platform specific details are added by that platform".
What main 659aa761 already does: tools/policy/rules_sync.mjs writes .claude/rules, .cursor/rules and Antigravity's .agents/skills and hooks from dev/governance/rules, .claude/skills and .claude/settings.json, and governance.yml runs its --check. tools/audit/seat/agy_sync_from_claude.py is a second route that builds Antigravity's plugin folder outside the tree from CLAUDE.md and what it links.
Do:
1. A table of every file Cursor or Antigravity loads (AGENTS.md, .cursor, .agents, the plugin's outputs, the agy_* pages): general text generated, general text written by hand, platform's own details.
2. Every general text written by hand moves into the generator's canonical source, or goes if it says the same. Platform details stand in ONE file per platform that the generator adds to its output, so a detail is never edited in a generated file.
3. One shared reading of the canonical rules for the two routes if that removes code. Not a third route.
4. `--check` refuses a hand edit of a generated file, a general rule missing on a platform and a stale plugin source; show each red once.
5. Names of tools that say Cursor only stay where they are Cursor's.
If the table shows that nothing is written by hand, the job ends with the table, the missing check and nothing else. No rule text changes. Run the self-tests of rules_sync.mjs and agy_sync_from_claude.py before and after. Nothing under .cursor/ or .agents/ is removed.
No other job owns these files; the RULINGS.md entries are fix-r12-records-rulings-4898's.
Push to refs/heads/handoff/r12-platform-rules with the pull-request body (tools/audit/seat/body_push.sh), the table in the body; it goes into the next tools batch. No pull request. No home paths or account names. DONE with head40, then end.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-stateless-docs-p1-platform-rules`