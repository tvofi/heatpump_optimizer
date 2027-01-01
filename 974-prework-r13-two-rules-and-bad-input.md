Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# prework-r13-two-rules-and-bad-input

Model: opus because it separates a live fault with a small sound repair from a class that needs a design.
Decision: which serious product bugs are repaired now as hotfixes, and which wait for round 13's plan. The owner, 31 December: "consider whether work on the critical/high ones can start or be preworked starting now so they don't leave serious bugs open for longer than needed, or if they have to wait for the architect planner".

tvofi/heatpump_optimizer, full history with tags; CLAUDE.md, dev/governance/roles/fixer.md and COMMON.md at main. Your issues: #3744 with #4732 (one fact decided twice, differently) and #4736 (a non-finite or out-of-range value let in). Read them with all comments, their groups in dev/programme/rosters/wave-r13-groups.json (refs/heads/handoff/audit-r13-roster), and what is merged for them.
1. Walk the whole of custom_components/heatpump_optimizer at origin/main for live instances of the class, the ones the issue names first, then the rest. For each: file and symbol, a reproducer on main with its null control, what a user sees (cost, cold rooms, wrong hot water, a wrong command to the pump, a wrong figure on the card), on which set-ups, how often. An instance already repaired: the pull request.
2. Sort each live instance:
   - NOW: a user can be harmed; the repair is contained in one module, chooses no new architecture, raises no budget, and would stand whatever the plan decides. For these write the failing test and the smallest sound repair as a patch, with its mutation proof and the touched test scripts green. No pull request.
   - PLAN: needs a shared rule, a move between modules, a design, or touches what another group will rewrite. For these write what the planner needs: every seam, the options with their cost, the reproducers as ready harnesses, and the order against other groups.
   - LOW: real, no harm to a user; one line.
3. Attack your NOW rows once more: would a finder or the planner undo this repair? Then it is PLAN. Every set-up in the combination matrix stays at least as good as today.
Point of security or privacy: write only that there is one for the owner.
On refs/heads/probe/pre-t-prework-r13-two-rules-and-bad-input: RESULT.md, first line `Prework: <n> now, <n> plan, <n> low` once done, INCOMPLETE until then; then a table, NOW rows first in order of harm; the harnesses beside it. Patches as commits on refs/heads/handoff-wip/prework-r13-two-rules-and-bad-input, one per instance, on origin/main. Push early: the first NOW row within 45 minutes if there is one. No attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `prework-r13-two-rules-and-bad-input`