R13-SEVERITY-TEXT (ADR-R13-017): the severity definition the owner approved on 1 January 2027 now stands once, in `COMMON.md` step 7, word for word. D11 and D13 point to it; the verifier and the judge read effect and reach from it; D14's stop rule carries the ruled limit of 10 medium faults a round. RCA-R13-2's finder levels stand as one line each in D1, D2, D4, D12 and D16. Policy text: the owner's approving review is needed.

To fit the per-file caps without a raise, non-binding prose in `COMMON.md`, `judge.md`, D1, D4, D12 and D16 is shortened: reasons and examples go (the #961 example, the quoted sentence of the 2026-11-13 rule, which `RULINGS.md` holds), and the obligations stay. `judge.md` keeps that scripted re-runs are the judge's measurement and the verdicts are the judge's own (`tools/audit/judge_batch.py` cites it), `COMMON.md` keeps that a disproved harness-gap lead names the gap, and D4's level is a limit a sentence names, in a house that raises it. `verifier.md` drops the flat-price parenthesis that `COMMON.md` step 5 carries. A reviewer should read the `COMMON.md` diff whole.

Not in this pull request, from the same study's list of edits: the `effect`, `reach` and `effect_size` fields in `finding.schema.json`, `audit-find.js` and `audit-verify.js`, and a check that computes the severity from them. They are the instrument side, outside the group's files; until they exist nothing mechanical refuses a severity that differs from the table.

## Head

`a964df2d153638fca9dc2f7cb45d54bae4320966`

## Mutation proof

A probe kept with the seat's results (`probe_once.py`, not in the tree) counts the definitions and the carried lines. At the base: 0 definitions, 3 superseded severity texts, 8 carried lines missing. At the head: 1, 0, 0. With D14's new clause deleted at the head it goes red again with one line missing.

## Null control

No file outside `dev/governance/` changes, so no kind of house is touched: `git diff --name-only origin/main...HEAD`. The architecture score, read at `5841b72fa8`, reads the change as NULL; the commit since edits prose in three of the same files.

## Approval

Pending: the owner's approving review at the head. Ruled before this pull request, on 1 January 2027: the severity definitions approved, and at most 10 medium faults a round as the limit for converged (`PLAN.md` section 9 on `plan/r13`).

## Figures

- policy caps and lint: `node tools/policy/policy_lint.mjs`
- sizes against caps: `node tools/policy/policy_lint.mjs --budgets`
- architecture score, `Architecture score: dS` line: `python3 tools/audit/archscore/score.py --diff origin/main`
- structure ratchet: `python3 tests/structure.py`
- scoped gate: `env GATE_SCOPE=auto bash tests/run.sh`

## Red checks

n/a: no check has run on this head; the red history was not read in this box and is read once per head before the merge.

## Forward-carry

`dev/programme/rosters/wave-r13-groups.json` is not edited here, it is the orchestrator's.

- The schema and vote fields named above need a stage before round 14's finders; the carry and its control stand in that group's entry. Carry: R13-AUDIT-UNIVERSE
- The carried levels marked uncrossed are printed by no step's enumerator, so a coverage row can close without them. Carry: R13-AUDIT-UNIVERSE
- Decision 0012, "D14's stop rule", states three conditions without the limit of 10 medium faults; `D14.md` is the live text and the decision owes one pointer to it. Carry: R13-POLICY-standin

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
