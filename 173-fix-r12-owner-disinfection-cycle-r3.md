Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model opus. You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/ first. Call the owner tvofi. Post your comms INIT line first; progress and inbox as CLAIM.md says; publish DONE with the head40 and end the session, no more signs of life. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. Do not walk the red history in your box (before prepr.sh, body_push.sh, review_packet.py or policy_lint.mjs --pr-body run once `git fetch -q origin refs/heads/dispatch/q12-claim && git show FETCH_HEAD:boxlint.sh | bash` and follow the line it prints). No home paths or account names in anything pushed. Open and edit no pull request.
Before the handoff run tests/mutation_table.py on your head merged with its base: every production site you add or edit is pinned or triaged there, with fast checks written in your group's own test script (pattern: tests/features_cycle.py on refs/heads/handoff-wip/r12-batch-c-work, commit 38f1c4ed). The body gives the unpinned count before and after. Reason: two batches arrived with hundreds of open sites and each cost hours at the end.

ROUND 3. Your predecessor's session has ended: CONTINUE from its refs, redo nothing that stands. Start at refs/heads/handoff/r12-owner-disinfection-cycle (ab74c97691), body on refs/heads/handoff-body/r12-owner-disinfection-cycle, notes on refs/heads/handoff-wip/r12-fix-r12-owner-disinfection-cycle-comms. Read the BLOCKED verdict eec4f392cb on refs/heads/probe/pre-owner-disinfection-cycle-ab74c976-local. BUILD:
(1) The block: in running_cycle.py a store that climbs is not stalled. Test with a 9 K drop on 300 L, and with a stop of Home Assistant during the climb; show both before and after. The reason text is given only when it is true.
(2) Note 2, same round: a tank kept hot all day writes its record 499 times a day against 24 on main. Write only when something a restart needs has changed, at most hourly; print the number (SD cards on small machines).
(3) Note 1 (a programme the pump ended itself while Home Assistant was stopped is started once more): repair it if it is a few lines, else name it in the body with a Carry.
Then a short difference review follows. No house details anywhere; no claim that water is or was unsafe. Hand off on the same refs.

The first round's brief follows, for the group's rules.

---
# R12-OWNER-DISINFECTION-CYCLE: a started disinfection must finish

Owner item, a health function, ahead of every other opus job but critical-path reviews. Fixer: opus, cloud.
Base: batch C at 79676ccdc0c1c6ec6f6a15619e385ca2af0e18e9 (its later heads add test rows only). Lands as its own small pull request right behind batch C.

## The fault (measured on one installation; no more may be asked about it)
The anti-legionella cycle is planned at the pump's full charge rate, books one or two quarter-hours for the climb, and ends when that planned time ends, whatever the tank reads. A pump that slows down near its top temperature (measured: about 4 minutes per degree above 50 C, up to 10) needs several times longer. So the command moves to another duty 1 to 5 K short, the attempt is recorded as failed, and is tried again a day later, without end.

## What must hold afterwards
1. Once a cycle has started, the hot-water duty is held until the credit rule is met or the cycle's existing upper time bound passes. A safety stop, a power cut-off or the user's own hand still ends it at once.
2. The planned climb uses the rate learned near the top temperature. With nothing learned it uses a cautious one, never the full rate.
3. The credit rule allows for the sensor's own step: a sensor that rounds, one that cuts decimals (the plan then aims above the target, the credit is not lowered), one that shows decimals.
4. The hold time already reached survives a restart, or the cycle starts over at once; it never waits a day for that reason.
5. A new installation has "never disinfected", not "disinfected now". An existing installation whose stored date is only the installation's own stamp must not read as confirmed; say how you tell the two apart, and what the user sees after the update.
6. The notice says which side ended the charge: the pump stopped by itself, the plan moved on, the bound passed. It proposes only what fits that cause. A dismissed notice comes back when the state gets worse (a further whole interval overdue).
7. The switch of the pump's own disinfection programme: if it falls back to off by itself, that is told to the user in the same notice; our code does not fight it.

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

Comms topic `fix-r12-owner-disinfection-cycle-r3`