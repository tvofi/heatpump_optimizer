Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# prepare-r13-workflow-trial

Model: opus because it designs a fair comparison and picks changes that carry little risk.
Decision: whether a fixed script in Claude Code leads a small change from repair to reviewed head better than the lead session does. The owner, 31 December: "Try it now".

tvofi/heatpump_optimizer, full history; read dev/governance/roles/fixer.md, fix-review.md, .claude/workflows/ (audit-verify.js as a working example; audit-fix.js and audit-wave.js are RETIRED: say why, from their history, and do not repeat it) and dev/governance/rules/gate-scoping.md at main. Nothing of this trial merges by itself: a workflow ends at a reviewed handoff head, and the merge gate, the owner's paths and the independent review stay as they are.
1. Pick five small changes (S) for the trial and five like them that go today's way, matched in kind and size, from the open issues and the accepted tool proposals (dev/programme/triage/r12-roundend.md on refs/heads/handoff-wip/r13-records-3, entries P883 on). No production code that round 13's plan may rework, no code-owned path, no file another open pull request changes, none of the text issues that wait for a behaviour change. If five pairs do not exist, say how many do.
2. Write the workflow script (one file, plain JavaScript, `export const meta` first): one change in, then fixer in its own worktree, mechanical checks run by a script and not by a model, an independent reviewer that sees the change and not the fixer's reasoning, at most two repair rounds, then the report. Structured results; every agent call with a model named and the cheapest that does the job; no agent waits by polling; what happens when an agent returns nothing. Under 10 agents a run.
3. Define the measure before any run: time from start to a reviewed head, tokens, repair rounds, the lead's own turns, faults the later merge gate or review finds. State the figure that counts as success (more than 20 % less time or tokens, no more faults) and what five pairs can and cannot prove. Take today's figures from the pull requests of the last ten days.
4. Check the script without running agents: syntax, the literal header, each branch by reading, and a dry run with stand-in results.
Push the script and its test to refs/heads/handoff-wip/r13-workflow-trial (under dev/audit/harnesses/ or .claude/workflows/, classified as gate-scoping.md asks). RESULT.md on refs/heads/probe/pre-t-prepare-r13-workflow-trial, first line INCOMPLETE until done, then `Trial: <n> pairs ready`; the pairs, the measure, the command to start one. No pull request, no attribution lines. Aim at an hour.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `prepare-r13-workflow-trial`