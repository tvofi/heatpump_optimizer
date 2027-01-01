Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-learned-edits-p1-r2

Model: sonnet because the missing check is spelled out in the verdict.
Decision: whether the learned-values change may land.

tvofi/heatpump_optimizer. Read CLAUDE.md, dev/governance/roles/fixer.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session. `git fetch --unshallow --tags origin`. Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any push. No home paths or account names.

Base: 098bc64556fb3a1fefaa22ff46e531e90d71129a (refs/heads/handoff/r12-learned-edits-p1). The fix review blocked it: refs/heads/probe/pre-learned-edits-p1-098bc645-local, verdict.md (d896b1e3), finding 1 (mutation-vacuous): read it whole.
Repair, exactly: (1) in the #4926 test section, a start with the setting unchanged leaves the stored document as it was (updated_at or the save count included), and a first start with an empty store writes nothing; no production line has to move; show the mutant (`and` replaced by `or` at dhw_learning.py:310) is red with it; (2) correct the row in the body that says the site is pinned by mutation-autofix; (3) note 2: the body says "Part of #4926", not "Closes", and names solar settings as not covered; (4) note 5: add the sentence on restarting the learning to docs/configuration.md where the setting is called a starting point. Push to refs/heads/handoff/r12-learned-edits-p1 with the body by tools/audit/seat/body_push.sh.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-learned-edits-p1-r2`