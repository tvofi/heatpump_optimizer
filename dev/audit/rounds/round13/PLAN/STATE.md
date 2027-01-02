# State of the round 13 plan

For a session that takes the plan over with nothing but this branch, `plan/r13`. Updated at every push.

## Done

- The planning workflow for round 13: `source/tool/` (audit-plan.js, its checker, its tests, and CHANGES.md with every change and why). `.claude/workflows/` is untouched; making it permanent is the group R13-AUDIT-PLAN-PERMANENT.
- Survey: eleven read-only seats, answers in `source/survey/`. The `.tsv` files give each finding its verdict, root and mechanism; the `.md` files explain them. `components.md`: seams, wrong-way calls, facts with two owners. `features.md`: every feature, who it may harm, its control. `moves-*.md`: measured architecture moves, and those refused. `intake.tsv`: every open issue and carry.
- Plan: 953 findings, 17 cards, 62 open groups, 64 owner items and 333 carries, each placed once, in 112 groups. Architecture, scenarios, 19 decisions, roster draft, projections, closing date, convergence proposal.
- Checks: `plan_check.py` PASS, `brief_lint.mjs` 0 errors, `objective-check` PASS.

- Attack: four seats against revision 1, 44 points, each answered in ATTACK.md; their own texts are in `source/attack/`. Revision 2 carries the changes, as one block at the end of `source/groups.py`.
- Revision 3: the owner's answers of 1 January (PLAN.md, section 9), the issue numbers, R13-NZONE-BARE-VALVES, and the plan review's first round (REVIEW.md), in later blocks of `source/groups.py`.
- Update 1: severities rated again (`source/RERATED.tsv`), what is high goes first; a block of `source/groups.py`, explained in UPDATE-1.md. Its prototypes are `source/prototypes/early-*.patch`, and with notes for the fixers `refs/heads/handoff-wip/r13-prework-patches`.
- The plan review's second and last round: four points, met (REVIEW.md, end); the last block of `source/groups.py`. OWNER.md is the plan on one page for the owner.

## Next

1. The plan goes to the owner with OWNER.md and the four points. Nothing starts from it before the answer, except the two hotfixes of v12.0.1 and the five repairs of v12.0.2.
2. An update for the late lanes (D3, class sweep): list only what changes in the `DELTA` of `source/groups.py`, and let `plan_check.py --previous <this PLAN.json> --late <ids>` prove that nothing else moved.
3. When v12.0.2 is out: take its five groups and their entry in `FIRST` out of `source/groups.py`, or mark them done, and run the dates again.

## How to change the plan

Every decision is data in `source/groups.py` (groups, findings, edges, moves, designs) and `source/prose.json` (views, facts, terms, risks, closing date). PLAN.md, ADRS.md and STATE.md are written by hand; the rest is generated. From the repository root, with `P=dev/audit/rounds/round13/PLAN`:

```bash
python3 $P/source/compose.py --repo .
python3 $P/source/tool/plan_check.py --plan $P/PLAN.json --register $P/REGISTER.json --cards $P/source/cards.json --live-roster <live roster file> --roster $P/roster/wave-r13-groups.json --items $P/source/items.json --contract dev/governance/roles/architect-planner.md --tree $P
node tools/policy/brief_lint.mjs $P/roster/wave-r13-groups.json
python3 $P/closing_mc.py --plan $P/PLAN.json --runs 1200
python3 tools/audit/seat/plan_audit.py objective-check --ref <commit> --plan $P/PLAN.json --register $P/REGISTER.json --previous $P/source/PREVIOUS-SETTLEMENT.json --write
```

Commit PROJECTION.json that the last command writes, run it again without `--write` at the new commit, then `tools/audit/seat/ref_privacy.py guard --ref plan/r13` before the push. The live roster is read at `690a3abad796` on `handoff/audit-r13-roster`; this plan never writes it.

## Decisions, and why in one line

| decision | why |
|---|---|
| No finding deferred, no smaller set of features | the owner's order of 1 January |
| Group by owner of the concern, 62 open groups joined into 41 | two groups on one seam would each build half an owner |
| One write door and one hold ledger before the other pump groups | 14 bugs of two classes come from sites each writing alone |
| The write door, and kernel and speed, first | the two longest chains start there |
| The card is not split this round | 16 groups edit it; a split would move every line under them |
| Target read as measured, the 40 % rule reported as not met | the duplicated physics is the real fault; keeping a copy to please the rule is refused. Ruled on 1 January: as measured now, a new rule from round 14 |
| Features first in their seam, text last | the owner's order; text corrected early is corrected twice |
| Round 12's baseline for the objective | it is the newest record the checker accepts |
| The closing date uses the pace round 12 reached | tokens, not edges, set the speed |
| Three groups at once in coordinator.py | the owner's cap of November; two would cost about two days. replan.py and so PROJECTION.json use two |
| Valves without a thermostat in a group of their own, not a need of v12.3 | a crash leaves some of them shut, which the owner accepted with a warning; their note may be turned back |
| Faults of high effect before everything else | five repairs are small and in the form the seams need; only the comfort price owes a note |
| The thermostat does not wait for the quick solve | the solve record carries the target; a slower answer is not a wrong one |
| The what-if page without warmth by day, in v12.2 | ruled; only that slider needed the thermostat and the new objective |
| Pause after the hold ledger, in v12.2 | Off must first give back every device |
| Where no sensor can see it, the plan's word still teaches | otherwise a house with only an indoor sensor stops learning |

Open questions to the owner: PLAN.md, section 9. Not to be reshaped without an edge after them: the two hotfixes in flight (late quarter, `fix/r13-hotfix-late-quarter`; climbing set point, `handoff-wip/r13-hotfix-setpoint-climb`). The set-point fix acts only where the pump's hysteresis is read; the designed change of the law stays with R13-HOTFIX-LIVE-1's carries and R13-SEAM-POWER-LOOP.

## Deviations from the approved plan

- 2027-01-01: R13-OWNER-PROPOSAL-TRIAGE (after R13-NZONE-BARE-VALVES) and R13-OWNER-PROPOSAL-BUILD (after it) added to the live roster, and the closeout waits for them. Reason: the round-end triage of proposals and the building of what it accepts are standing rules; the plan had left the groups out. No product group, edge or move changed.
- 2027-01-02: seven small groups added to the live roster from the night's findings; no planned group, edge or move changed. R13-HUNG-CYCLE, R13-FROST-LEG, R13-AWAY-TIME and R13-ZONE-THERMOMETERS: faults in v12.0.0 (an update that never returns leaves the pump off, the frost hold heats the rooms in a hot-water step, the card saves the wrong return hour, zones made on the later form pages are never read); each is contained in one file and planned for v12.0.1. R13-OUTLET-OFFSET: a mixing valve's outlet sensor that reads low moves the learned curve, new in v12.0.0. R13-TANK-COLD-ALARM (after R13-MESSAGE-PATH): a tank under 40 degrees is told by the cold alarm, decided on 2 January. R13-SAVING-HOUSE (after R13-HONEST-SAVING and R13-SEAM-OBJECTIVE): the house the saving is measured against is carried on from plan to plan, so the month's figure is right. None is on the longest chain; R13-VERIFY and the closeout wait for all seven.
