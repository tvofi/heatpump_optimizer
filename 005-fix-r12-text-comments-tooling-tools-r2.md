Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-text-comments-tooling-tools-r2

Model: sonnet because specified text work with oracles.
Decision: whether the blocked tooling comment half is true enough to land.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first; publish DONE with the head40 and end the session.

Base: the tools batch head 25e21cba8e36db9b252c6994eee083f595340870 (refs/heads/handoff-wip/r12-batch-tools2) merged with batch F's head 266b007092f0f92ba9a32388a397227a610d4a72 (refs/heads/handoff-wip/r12-batch-f3 or as fetched by sha); you start stacked on both and say so in the body.
Your group is R12-TEXT-comments-tooling: read its row on refs/heads/handoff/audit-r12-roster (dev/programme/rosters/wave-r12-groups.json) for the brief, the finding ids and the carries. Re-verify each finding at your base first: a sentence that is true there is reported as cured, not edited; skip what stateless-moves (19889418) and tools-stable already fixed. Write each text to the behaviour at your base. No file is deleted or moved. Run the text checks (brief_lint, policy_lint, tests/entities.py for what you touch) as the oracles.
Overlap, owners: stateless-moves (19889418) and platform-rules (8d8c15c19f) are in your base and own their moves; the playbook seat owns the playbook and closeout text.
This job takes only the findings whose file is under tools/; fix-r12-text-comments-tooling-tests owns tests/ and dev/audit/harnesses. Edit no file outside your half; a finding elsewhere is named in the body. Comments and sentences only, no behaviour change.
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first; before prepr.sh, body_push.sh or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints. Open no pull request. No home paths or account names in anything pushed.

Hand off as refs/heads/handoff/r12-text-comments-tooling-tools, body on refs/heads/handoff-body/r12-text-comments-tooling-tools (tools/audit/seat/body_push.sh).


## Round 2: the repair (overrides the base and finding instructions above where they differ)

The review blocks head 1f8f10500d478c3cb001023bbe43cf8b93ecd3e2 (comment-false): `git fetch -q origin refs/heads/probe/pre-text-comments-tooling-tools-1f8f1050-local` and read verdict.md whole. Start from that head, not from the batch heads. Fix every finding it lists under this group, each sentence checked true at the head; where a split sentence lost or reversed its meaning, restore the base's meaning. Then re-read every sentence your round-1 commit changed for the same two faults and fix those too. Prose only. Hand off on the same ref and body ref.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-text-comments-tooling-tools-r2`