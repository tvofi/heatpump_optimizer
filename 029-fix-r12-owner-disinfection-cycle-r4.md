Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model sonnet. You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/ first. Call the owner tvofi. Post your comms INIT line first; progress and inbox as CLAIM.md says; publish DONE with the head40 and end the session, no more signs of life. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. Do not walk the red history in your box (before prepr.sh, body_push.sh, review_packet.py or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints). No home paths or account names in anything pushed. Open and edit no pull request.
Before the handoff run tests/mutation_table.py on your head merged with its base: every production site you add or edit is pinned or triaged there, with fast checks written in your group's own test script (pattern: tests/features_cycle.py on refs/heads/handoff-wip/r12-batch-c-work, commit 38f1c4ed). The body gives the unpinned count before and after. Reason: two batches arrived with hundreds of open sites and each cost hours at the end.

Model: sonnet because the repair is spelled out and structure.py is its oracle.
Decision: whether disinfection r4 passes structure.py on the tree joined with v11.1.1, so that it can be tested and batched.

ROUND 4, urgent, a spelled-out repair. Your predecessor has ended: start from 3a502952b83f7215fb96ee33d5c8cb6eb4febf8e (refs/heads/handoff/r12-owner-disinfection-cycle), merge 95d258172f6954be06457e459bf3642b65434a26 (the v11.1.1 head; fetch refs/pull/4922/head). On the joined tree tests/structure.py fails by one line: inherited_excess_loc 809 > 808. Pay that line by simplifying code of THIS group: no budget raise, no behaviour change, no line joined just to fit, the 40-word comment rule kept. Record the measured tests/structure_budgets.json. Then run structure.py, comment_ratchet.py, typing_ruler.py with mypy, class_ratchet.py, tests/features_dhw.py whole and mutation_table.py (exit 0; an edited site gets its pin again). Hand off on the same refs (handoff/r12-owner-disinfection-cycle, body on handoff-body/). Comms topic `fix-r12-owner-disinfection-cycle-r4`. A delta review follows.

Owner, 2026-12-25: "When you do optimizations like this, be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension." In practice: no gate, threshold or branch that exists because one test row failed; a limit comes from physics, a user setting or a measured budget; one judgement of a plan, not one per arm; the handoff lists every rule and constant it adds with its reason and what happens without it, and the architecture score before and after. Review blocks on a special case without a general reason.

The first round's rules, for the group's scope.

## Scope and rules
- Look first at what batch C (cycle lifecycle, 99b7ade1) and batch D (combi store limit: the disinfection temperature holds only while the cycle is due or running) already changed; do not build a second owner of the cycle.
- D12 matrix, before and after per row: hot-water tank alone, combi store, coil in a tank, immersion heater present, pump with and without its own programme, readings each minute and every 28 minutes. No row worse in comfort or cost beyond null noise outside the cycle itself; rows without hot water byte-identical. State what a longer cycle costs in kWh.
- Null: a tank that follows the planned rate is credited today and stays credited, with the same plan.
- Failing test first; tests/mutation_table.py on the merged head with every added production line pinned (pattern: tests/features_cycle.py); structure.py, typing_ruler.py with mypy, ci_ratchet's own check, every committed table.
- User text in every language the card and the integration carry; README and docs where they describe the cycle. No house details anywhere, no claim that water is or was unsafe: say what the program did and did not confirm.
- Handoff ref handoff/r12-owner-disinfection-cycle, body on handoff-body/. Progress and inbox as CLAIM.md says.

If you find that this needs a design decision beyond the seven points, ask through your comms ref and go on with the rest.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-disinfection-cycle-r4`