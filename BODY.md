Records round 11's round-end proposal triage at dev/programme/triage/r11-roundend.md, for the orchestrator to route its ACCEPTs through `roster_edit.py` citing `triage: dev/programme/triage/r11-roundend.md#P<n>`. First pass (P801 to P816): the 61 proposal files at 9c8b3a9c33 of `dispatch/r11-roundend-proposals`, the round-end carries on `handoff/audit-r11-roster` at 3b798d907a, and the earlier triage files, so no id is ruled twice; six ACCEPTs (P805 to P810), three DEFERs (P811 to P813), four REJECTs of what main or an earlier ruling already answers (P801 to P804), one REJECT as "leave" (P814), two LOGs (P815, P816). Delta pass (P817 to P834): the 13 roster groups at `resume.stage: deferred` on `handoff/audit-r11-roster` at 8d28d48e18 and five proposals filed after 9c8b3a9c33, each group with its stage edit, ending in a `ROSTER-EDITS` block for the orchestrator to apply at merge. No production change; the only files are under `dev/programme/`, already classified by that prefix on `tests/closure.py`'s `INERT` list.

## Head

`65e38bf01193c50e96d65abc4f5ca95840d5dd74`, on origin/main 88962284d8fda02333bde8b3f56a22a9222710ce (merge base; origin/main read at 3f85f410e7, 2026-12-18T12:13Z). It adds one commit to 0aceafdc: the section `## Delta pass (2026-12-18)` (P817 to P834) in `dev/programme/triage/r11-roundend.md`, and this PR's delivery row naming the delta pass. Repairs at this head: the `## Red checks` section that `pr-contract` refused at 0aceafdc now names each red.

## Mutation proof

n/a: a prose record under `dev/programme/`, no executable line; `tests/closure.py select --diff $(git merge-base origin/main HEAD)` reads `MODE: SCOPED -- 0 script(s) run`.

## Null control

Each "on main" line in the file is a `git grep`, `git ls-files` or `git log` at its stated commit; where the searched name returned nothing, the ruling reports the seam open (P820, P822, P826, P829), and where it returned a hit the ruling reports it landed (P817, P819, P821, P822 carry 1). The deferred set is a rule's output: `jq '.groups[] | select(.resume.stage=="deferred")'` on the roster at 8d28d48e18 prints exactly the 13 groups P817 to P829 rule. `git diff --stat $(git merge-base origin/main HEAD)...HEAD` lists the triage file and the delivery row and nothing else.

## Figures

- `python3 tools/audit/machinery_ratchet.py --check --base 860a9d61df78701ebde772114c5f5c7422fe9d86 --head 0aceafdc4f6f5166545b32c6cca1dbd83f68b9e2 --pr 4344` -> `FAIL target nonproduction_merges 412 <= 406 + band 5 (307 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`.
- Control, the same command with `--base 7bf6b58b01cadd64932a6dca8465409a5f97a8c6` (before #4345 merged) -> `ok target nonproduction_merges 411 <= 406 + band 5`.
- At this branch's merge base, `--base 88962284d8fda02333bde8b3f56a22a9222710ce` -> `FAIL target nonproduction_merges 412 <= 406 + band 5 (305 merge(s) past anchor ...)`; at `--base 3f85f410e7` -> `FAIL target nonproduction_merges 413 <= 406 + band 5`.
- `python3 tools/audit/machinery_ratchet.py --measure` at 3f85f410e7 -> nonproduction_merges 412, target 406, merges_past_anchor 308.
- `python3 tools/audit/seat/loop_ledger.py` at 3f85f410e7 -> `k none (no countermeasure)`; hotfix share W48 to W51 0 of 23, 1 of 105, 5 of 61, 0 of 12.

## Red checks

- `gate`: the roll-up of `governance / policy-docs` and `pr-contract / pr-contract` below; nothing else is owed.
- `governance / policy-docs`: the machinery target, not a defect of this diff. Its log at 0aceafdc reads `FAIL target nonproduction_merges 412 <= 406 + band 5`; the same check at base 7bf6b58b01, before #4345 merged, reads `ok target nonproduction_merges 411 <= 406 + band 5` (Figures). The candidate passes once production merges drop the window's oldest non-production rows. Answer: pay by production merges (`ratchet-budgets.md`, the machinery section). There is no cheaper detector: the ratchet is the detector.
- `pr-contract / pr-contract`: red at 0aceafdc on that body's missing `## Red checks` entries; this body answers it, and `node tools/policy/policy_lint.mjs --pr-body` reads it clean.
- `tests / nightly-status`: not in `merge_train.py owed-reds`; owes nothing.

## Forward-carry

none

## Friction

- proposal-triage.md: cost: `dispatch/r11-roundend-proposals` still pointed at 9c8b3a9c33 when this pass read it, so P-R11-PRUNE-LIVE-REF-FILTER and P-R11-STRESS-SWEEP-MARGIN were ruled from their dispatch summaries (P830, P831 DEFER). Carry: dismissed: both DEFERs name what changes them
- defect-root-cause.md: cost: `tools/audit/seat/failure_logs.sh 4344` exited 2 at its `gh pr view` read in a cloud seat with only `gh api`; the reds were read through `gh api .../check-runs` instead (P824 records it). Carry: dismissed: logged as P824's instance for the next round-end triage

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
