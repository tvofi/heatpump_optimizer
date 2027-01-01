Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-help-page

Model: opus because it decides what an owner is told when the heating misbehaves.
Decision: the design of the troubleshooting page, so that it can be built when round 13's fix phase opens.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: nothing here merges before v12.0.0 is tagged. No pull request; push to your own result ref only. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. Follow dev/governance/roles/designer.md at main; the note goes on refs/heads/design/r13-help-page. Never production code. Take the coming version as the ground: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc on refs/heads/probe/pre-t-brc-preview-1925 holds the combi stores that ship with v12.0.0.

A page without AI that helps an owner find out why the house is too cold, too warm, short of hot water, expensive, or why the pump does or does not run.
- It runs every check the program can make and lists each with its result, also those that could not be made, and why. About ten symptoms lead to the checks that matter for them.
- "Copy report" gives a text the owner may paste elsewhere: show exactly what is in it before it is copied, and leave out addresses, names, tokens and positions.
- Evidence that is missing today and must be added: the reason for each command to the pump, what the card refused, real connection errors, notices and set-up answers in the diagnostics download.
- It reads what is in memory. It solves no plan and does not run the debug self-tests. Say how its cost is measured on a slow device before release.
- It works for every kind of installation in the setup matrix (dev/governance/dimensions/D12.md): name for each check where it does not apply and what the page then says.
- It comes after the removal of assistant.py and assistant_flow.py. Give the order of files with that work (config_flow.py, the card, strings.json, the translations) and the size of each step under the size limit.
- Six languages besides English; light and dark, desktop and mobile. Drawings as text or SVG in the note.
Give the list of checks as a table: symptom, check, the value it reads (file and function), what is shown when it is fine, when it is not, and when it cannot be told. A check without a value in the program today is marked as new.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-help-page`