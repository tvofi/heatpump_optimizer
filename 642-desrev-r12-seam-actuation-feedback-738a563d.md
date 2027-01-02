Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the Design Reviewer of R12-SEAM-actuation-feedback. Your full brief is PROMPT.md of commit c66189a9eab80bc0406a38f391d796201707a0f6: `git fetch origin c66189a9eab80bc0406a38f391d796201707a0f6 && git show c66189a9eab80bc0406a38f391d796201707a0f6:PROMPT.md`. Read all of it and follow it exactly.

Additional points for this review (from the orchestrator). The group is production, size L, no prior round; the note is design.md on design/r12-seam-actuation-feedback at 738a563d039e6f3a2cd4ebdaad29d1c13dd018ed. Answer each in your verdict:
1. The "decision: owner" row (no loop where the controlled temperature is not read) carries a default the orchestrator accepts for now under tvofi's standing rule. Judge whether that default is the safer one for an existing installation that upgrades, and say what a user of that setup would see change.
2. Read the second row's known limit (inlet starting under the gate) and say whether two starts is a regression against today's behaviour.
3. Check the claim that no budget raise is needed and that coordinator.py gets one call.


Comms topic `design-reviewer-r12-seam-actuation-feedback`