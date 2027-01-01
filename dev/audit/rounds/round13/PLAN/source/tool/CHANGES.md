# audit-plan.js, the local copy for round 13: what changed and why

Compared line by line with `architect-planner.md`, `plan-review.md`, decisions 0015 and 0018, `objective.json` and the tools at main `080843615d`. Nothing under `.claude/workflows/` is touched; the landing is group R13-AUDIT-PLAN-PERMANENT of the plan.

Files: `audit-plan.js` (the workflow), `plan_check.py` (the plan's completeness, 40 self-test checks), `make_packs.py` (one list of findings per seam), `merged_bodies.py` (last round's merged groups for `settle`), `test_audit_plan.mjs` (every refusal of the workflow against a planted fault, 32 checks). Run both tests:

```bash
python3 plan_check.py --self-test && node test_audit_plan.mjs
```

## The seven known points

| # | was | now |
|---|---|---|
| 1 | target 22.7 and round 11 as defaults | no default for either. `plan_check.py` reads the number for the round out of the contract (22.7 in round 12, 22.2 from 13) and refuses a plan that states another |
| 2 | last round's plan looked for under `PLAN/` on the register branch, its absence read as "a first plan" | `previous_sha` is required, the folder is found on that commit whatever its case, an absent plan refuses in the workflow and again in `plan_check.py` |
| 3 | read and wrote `.claude/workflows/wave-r<N>-groups.json` | the live roster is read from its branch and never written; the draft is `dev/audit/rounds/round<N>/PLAN/roster/wave-r<N>-groups.json`, which `plan_audit.py` accepts as a pin. A pin at the live path refuses. `audit-verify.js` still writes the old path: same landing group |
| 4 | only a dropped or doubled finding refused | the same for open cards, open roster groups and owner items, and for an item placed in no planned group or closed without a reason |
| 5 | refactoring only "where findings fall short" | the target is a floor; refactoring and deduplication need no finding; a list of every seam searched and the best move left there is required |
| 6 | owner items, one source of truth, late lanes, delta unknown | `items.json` carries them; a fact left with two owners and no check refuses; late lanes name files, groups that may start and groups that wait; `delta` places each late finding once and refuses a silent move or a started group reshaped in silence; an owner feature deferred or refused is a refusal |
| 7 | one agent for four steps, the register in the prompt | survey seats per seam, each with a task file and an answer file; no prompt carries a finding, a roster or another seat's text; the plan is one architect's |

## Found beside them

8. `settle` ran without `--bodies`. It then reads every group as unmerged: on round 12 it printed 865 missed predictions where 226 are. `merged_bodies.py` names the merged groups.
9. `check_scopes.py` needs `--repo`; the old prompt never called `--open-cards` at all.
10. The plan was returned through JSON fields and written back by another agent, so a long plan could be cut or reworded on the way. Plans are files now; replies are counts and paths.
11. A pack must be answered row for row: a seat that read 50 of 53 findings refuses, and so does one whose answer is missing.
12. The spread rule (no metric above 40 % of the gain, at least three classes) was prose in a prompt. It is arithmetic in `plan_check.py`, together with "the moves sum to the projection".
13. Every scored move must name its ADR and its fitness functions; before, only the prompt asked.
14. Cycles and edges to groups that do not exist are refused before `replan.py` meets them.
15. `brief_lint.mjs` without a path reads only the old roster folder (also finding D5-s10-03); the draft's path is given now.
16. A scan of the plan folder refuses local paths and private sources before the push.
17. The publish step compares origin's tip with the commit it checked, and commits only the plan's folder.
18. `phases` in `meta` were plain strings; they are `{title}` objects, as the Workflow tool asks.
19. Stages can be run one by one (`stage`), with the calling session as the architect (`architect: "session"`). The review stage then makes no revision of its own.

## Kept

A null agent is never read as an empty answer; a cut-off JSON text refuses; a group without a move entry refuses; an empty roster refuses; lint and objective check stop the push; a published commit is 40 hex; a review answers for the SHA it read; two revisions at most, then the owner; pushes are never forced; no pull request.
