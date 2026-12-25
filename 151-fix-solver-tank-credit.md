Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-solver-tank-credit (size M), approved plan move handoff/audit-r12-plan-nzone-amend d3822d50 (its evidence: dev/audit/rounds/round12/plan/nzone-amend/ev/tank_pricing.py and .txt at that ref).
Stack on #4871's reviewed head a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f (git fetch origin refs/heads/handoff/r12-fix-4871-m1), not on main; say `stacked on a1a4c839` in the body.
Finding texts: design-input/r12-finding-texts 50a5698172, findings/D<n>.md; read yours before you hand off; an id without a section there stays an open carry, named as unbuilt, nothing more. If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c; no other scope edits. tests/features.py has about 30 text units left in its scope: new checks and comments go into the features_* files.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.
Push to refs/heads/handoff/r12-fix-solver-tank-credit and the body with tools/audit/seat/body_push.sh.

## group.json
{
 "group": "R12-SEAM-solver-tank-credit",
 "lane": "CORE",
 "kind": "defect",
 "class": "production",
 "severity": "medium",
 "size": "M",
 "issues": [],
 "fixes": [],
 "findings": [],
 "merged": {},
 "classes": [
  "N-wrong-law"
 ],
 "seam": "solver",
 "hot_files": [
  "optimizer.py",
  "ledger.py"
 ],
 "fixture": false,
 "owner_gate": null,
 "rca": [],
 "architect_note": "The solver values stored heat at what it cost. Two defects of the savings reference, both outside what R12-NZONE-SOLVER's null control lets it change. (1) Tank credit: optimizer._terminal_cost and optimizer._deferred_energy_cost price the whole gap of a tank at the COP of its cap temperature, the worst COP of the span. One pure function prices heat between two tank temperatures at the COP met on the way, integral of mass / marginal_cop(T) dT; both functions call it, and the scalar and batch forms of the terminal cost stay bit-equal. (2) Held state: optimizer._thermostat_held_state, through _held_zones, starts the reference of a two-floor house with both floors at the target, which the plant does not hold. It starts from the state the plant holds. ADR-R12-052 is the approved shape; no designer is owed.",
 "effort": "high",
 "model": {
  "fixer": "opus",
  "reviewer": "opus",
  "rca": "opus",
  "runner": "haiku",
  "record": "sonnet"
 },
 "fixerModel": "opus",
 "reviewerModel": "opus",
 "after": [
  "R12-SEAM-solver-objective"
 ],
 "files": [
  "custom_components/heatpump_optimizer/optimizer.py",
  "custom_components/heatpump_optimizer/ledger.py",
  "tests/physics_metamorphic.py",
  "tests/features_plan.py"
 ],
 "brief": "R12-SEAM-solver-tank-credit (plan/r12 deviation of 2026-12-24, ADR-R12-052). The solver values stored heat at what it cost. Two defects of the savings reference, both outside what R12-NZONE-SOLVER's null control lets it change. (1) Tank credit: optimizer._terminal_cost and optimizer._deferred_energy_cost price the whole gap of a tank at the COP of its cap temperature, the worst COP of the span. One pure function prices heat between two tank temperatures at the COP met on the way, integral of mass / marginal_cop(T) dT; both functions call it, and the scalar and batch forms of the terminal cost stay bit-equal. (2) Held state: optimizer._thermostat_held_state, through _held_zones, starts the reference of a two-floor house with both floors at the target, which the plant does not hold. It starts from the state the plant holds. ADR-R12-052 is the approved shape; no designer is owed.\n\nEvidence, tank credit (design-verdict/r12-nzone-solver cb8da0f715): at a flat price, main ships a tank charge of 26.60 to 48.2 C with a published saving of 1.6533 on BLAS kernels Haswell and SkylakeX, and leaves the tank at 26.60 C with saving 0 on Prescott and Nehalem. #4871 leaves it at 26.60 C on all four, but keeps the mispricing: a fixed charge, no solve, reads +1.1661 in the settlement and +1.0789 in the objective.\nThe COP of the tank's END temperature is not the fix. The plan's pricing script (ADR-R12-052 names it) prices 18 fixed charges on the #4871 head: the cap COP over-credits 8 of 18, the end COP 2 of 18 (up to +0.741, at 7 C outdoors), the span 0 of 18.\nEvidence, held state (same script, `two`): the two-floor unvalved house at a flat price publishes -2.1699. With the reference started from the plant's own steady state it reads -0.2352. So the held state explains 1.93 of 2.17. The other 0.2352 is above the oracle's 0.05 and has no cause yet: find it, or state it in the body with the oracle still strict on it.\n\nFailing tests first, tests/physics_metamorphic.py: the two fixed-charge strict xfails of #4871 become plain checks, widened to outdoor -10, 0 and 7 C and to charges of 1, 2 and 4 steps; the two-floor flat-price strict xfail becomes a bounded check. Then re-run the three settlement mutants that survived #4835: the settlement's sign flipped, the start gap dropped, the tank's own COP correction removed.\nThe other direction must hold too: on a day whose price spread pays for storage, the valved house still charges its tank. If the span price ends storage there, stop and report.\nSame rule, same pull request: the hot-water row of _deferred_energy_cost, which prices its gap at the setpoint's COP. Measure it first.\nNull controls: cop_flow_carnot off, no valve, or a tank below the store threshold: tank figures bit-identical. One-zone house: held state bit-identical. Two-floor house: the plan does not change through (2), only the published saving.\nMoves: the published saving, so REFERENCE_BASIS in ledger.py goes up once for both parts and its pin with it; plans and value-bearing goldens of valved houses, claimed with their direction, never re-recorded.\nMatrix (D12): one and two floors; no valve, manual, smart, slab shunt; buffer none, small, store; hot water off, separate, combi; second source absent and present; wood tank absent and present.\nOrder: stacks on #4871 and starts now. #4859 rewrites _terminal_row_cost and _deferred_energy_cost as well: whichever merges second restacks. Merges before R12-NZONE-SOLVER, which waits on it. No budget raise. Do not touch coordinator.py.",
 "source": "audit",
 "carry": [],
 "wave": 12,
 "resume": {
  "stage": "not-started",
  "branch": null,
  "commit": null,
  "last_step": null,
  "next_step": "dispatch fixer.md now, stacked on #4871",
  "pr": null
 },
 "gates_finders": false,
 "prework": {}
}


If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-solver-tank-credit`