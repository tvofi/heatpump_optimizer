# State of the round 13 plan

For a session that takes the plan over with nothing but this branch, `plan/r13`. Updated at every push.

## Done

- The planning workflow for round 13: `source/tool/` (audit-plan.js, its checker, its tests, and CHANGES.md with every change and why). `.claude/workflows/` is untouched; making it permanent is the group R13-AUDIT-PLAN-PERMANENT.
- Survey: eleven read-only seats, answers in `source/survey/`. The `.tsv` files give each finding its verdict, root and mechanism; the `.md` files explain them. `components.md`: seams, wrong-way calls, facts with two owners. `features.md`: every feature, who it may harm, its control. `moves-*.md`: measured architecture moves, and those refused. `intake.tsv`: every open issue and carry.
- Plan: 955 findings, 17 cards, 62 open groups, 62 owner items and 333 carries, each placed once, in 101 groups. Architecture, scenarios, 18 decisions, roster draft, projections, closing date, convergence proposal.
- Checks: `plan_check.py` PASS, `brief_lint.mjs` 0 errors, `objective-check` PASS.

- Attack: four seats against revision 1, 44 points, each answered in ATTACK.md; their own texts are in `source/attack/`. Revision 2 carries the changes, as one block at the end of `source/groups.py`.

## Next

1. The independent plan review, which the orchestrating session starts; only `Plan review: approve` sends the plan to the owner.
2. Issue numbers: about 555 low findings are being folded into 27 checklist issues. Put the numbers in `source/TABLE.tsv` (column `issue`) and generate again. The plan is keyed by finding id, so nothing else changes.
3. An update for the late lanes (D3, class sweep, severity rated again): list only what changes, and let `plan_check.py --previous <this PLAN.json> --late <ids>` prove that nothing else moved.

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
| The card is not split this round | 13 groups edit it; a split would move every line under them |
| Target read as measured, the 40 % rule reported as not met | the duplicated physics is the real fault; keeping a copy to please the rule is refused. The owner decides |
| Features first in their seam, text last | the owner's order; text corrected early is corrected twice |
| Round 12's baseline for the objective | it is the newest record the checker accepts |
| The closing date uses the pace round 12 reached | tokens, not edges, set the speed |
| Three groups at once in coordinator.py | the owner's cap of November; two would cost three days. replan.py and so PROJECTION.json use two |
| Pause after the hold ledger, in v12.2 | Off must first give back every device |
| Where no sensor can see it, the plan's word still teaches | otherwise a house with only an indoor sensor stops learning |

Open questions to the owner: PLAN.md, section 9. Not to be reshaped without an edge after them: the two hotfixes in flight (late quarter, `fix/r13-hotfix-late-quarter`; climbing set point, `handoff-wip/r13-hotfix-setpoint-climb`). The set-point fix acts only where the pump's hysteresis is read; the designed change of the law stays with R13-HOTFIX-LIVE-1's carries and R13-SEAM-POWER-LOOP.
