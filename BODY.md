Records round 11's round-end proposal triage at dev/programme/triage/r11-roundend.md, for the orchestrator to route its ACCEPTs through `roster_edit.py` citing `triage: dev/programme/triage/r11-roundend.md#P<n>`. First pass (P801 to P816): the 61 proposal files at 9c8b3a9c33 of `dispatch/r11-roundend-proposals`, the round-end carries on `handoff/audit-r11-roster` at 3b798d907a, and the earlier triage files, so no id is ruled twice; six ACCEPTs (P805 to P810), three DEFERs (P811 to P813), four REJECTs of what main or an earlier ruling already answers (P801 to P804), one REJECT as "leave" (P814), two LOGs (P815, P816). Delta pass (P817 to P834): the 13 roster groups at `resume.stage: deferred` on `handoff/audit-r11-roster` at 8d28d48e18 and five proposals filed after 9c8b3a9c33, each group with its stage edit, ending in a `ROSTER-EDITS` block for the orchestrator to apply at merge. Final delta pass (P835 to P848, 2026-12-19): the proposals filed after the delta pass's 12:13Z read (the friction RCA's countermeasures at 5610ca0c97 of #4357, the class-open addendum, P-CIPROXY-MUTATION and P-CIPROXY-STAMP-BASE, the seat-ledger workaround lines), with a correction to P816; and the owner ruling of 2026-12-19 ~14:45Z (chat) that the six round-12 ACCEPT groups do not gate round 12's finders, recorded on P805 to P810 with a second `ROSTER-EDITS` block of `set-field <group> gates_finders false`. No production change; the only files are under `dev/programme/`, already classified by that prefix on `tests/closure.py`'s `INERT` list.

## Head

`6b7742c74e8bfbb528c6ea00f2cd26b519a7b3a4` adds one commit to `8bbcf1534368b937e77f6fddb27e7c8e2f2755dc`: the section `## Final delta pass (2026-12-19)` (P835 to P848) in `dev/programme/triage/r11-roundend.md`, a `Finder gate:` line on each of P805 to P810, the corrected class-open line of P816, the build list and a second `ROSTER-EDITS` block. origin/main read at 20d2f3a9e5 (2026-12-19T15:00Z); `git merge-tree --write-tree origin/main HEAD` exits 0, so main is not merged in.

### Final delta pass rulings

| ruling | proposal | verdict | measured basis |
|---|---|---|---|
| P835 | P-R11-FRICTION-REVIEW-EARLY-RED | ACCEPT, design input of R12-DESIGN-REVIEW-READINESS | 65 of 114 red-at-review blocks in flight; 34 of 108 min a cycle (31%) |
| P836 | P-R11-DISPATCH-UNIT-REDS | ACCEPT, design input of R12-DESIGN-REVIEW-READINESS | 18 blocks, 17 min a cycle (16%); 1.08 s a dispatch |
| P837 | P-R11-FRICTION-CARRY-SHADOW | ACCEPT, design input (shadow only) | 147 moved-head re-verifications, 139 min a cycle; about 3 s a replay |
| P838 | P-R11-FRICTION-VERDICT-VOCAB | ACCEPT, design input | 27 re-cut or override dispatches, 2.5 min a cycle (lower bound); about 0 s a parse |
| P839 | P-R11-FRICTION-MUTATION-RULE-C | ACCEPT, item of R12-INSTR-PREPR-SIMPLIFY | 5 blocks since 12-03, 7.5 of 78 min a cycle (9.6%, root-cause skip); 1.6 s a run |
| P840 | P-R11-FRICTION-PIN-KILLED-CLAUSE (policy) | ACCEPT, item of R12-INSTR-PREPR-SIMPLIFY, conditional on P843 | 15 PRs / 19 entries; negative standing cost; #4349 shows the invariant needs the ciproxy half |
| P841 | P-R11-LANG-SUBSET-LINE | ACCEPT, item of R12-INSTR-PREPR-SIMPLIFY | 4.1 h a day benefit against 0.19 h a day cost; 1 legitimate line in 18 shadow heads |
| P842 | P-R11-D12-CELL-LEDGER (widened), the caller line, P-R11-WRITER-READERS | DEFER | widened ledger catch unmeasured (0 of 5 as proposed); caller-line false-positive rate unmeasured; 3729 shadow unreported |
| P843 | P-CIPROXY-MUTATION | ACCEPT, orchestrator's ciproxy template now | main `tests / mutation` red 1.9 h after #4349, one opus hotfix seat; 1 to 3 min a run |
| P844 | P-CIPROXY-STAMP-BASE | ACCEPT, orchestrator's ciproxy template now | one 100-min run spent on a false stamp refusal; one-line cost |
| P845 | P-R11-STRESS-SWEEP-MARGIN, second instance | ACCEPT, item of R12-CI-STRESS-SCOPE | P831's condition met: #4349 A/B delta +0.11% with the base over budget |
| P846 | P-R11-CARRY-BASE-RECHECK | ACCEPT by P813's binding, item of R12-INSTR-OWED-LINES | 18 distinct closed-at-base carries since 12-12 against a bar of 1 a week |
| P847 | review_packet tree, P-R11-ADMIN-MERGE-CARRY, P-R11-MINT-FIRES-REVIEWER | ACCEPT, design inputs of R12-DESIGN-REVIEW-READINESS | at least 6.4 h head-to-reviewer in one day over seven instances |
| P848 | eight out-of-tree or single-instance items | LOG | one instance each, or out of tree, or nothing left to rule |

Finder gate: R12-INSTR-REF-PRIVACY-ATTRIB, R12-INSTR-PREPR-SIMPLIFY, R12-CI-STRESS-SCOPE, R12-RATCHET-LOCAL-ROWS, R12-INSTR-OWED-LINES and R12-DESIGN-REVIEW-READINESS each read `gates_finders` false (owner ruling 2026-12-19 ~14:45Z, chat). The final delta pass adds no group and no non-production merge.

Earlier heads:

`8bbcf1534368b937e77f6fddb27e7c8e2f2755dc` merges main `82fd691` into the previous head: an automatic merge by the orchestrator, no resolution (the machinery ratchet graded policy-docs at an old base (419 > 406+5); current main reads 404, so a fresh event clears it). The reviewed code is unchanged.

`d156b7c086155efc099384b8d3313bcbe63eb32d` merges the authored code head `65e38bf01193c50e96d65abc4f5ca95840d5dd74`.

`65e38bf01193c50e96d65abc4f5ca95840d5dd74`, on origin/main 88962284d8fda02333bde8b3f56a22a9222710ce (merge base; origin/main read at 3f85f410e7, 2026-12-18T12:13Z). It adds one commit to 0aceafdc: the section `## Delta pass (2026-12-18)` (P817 to P834) in `dev/programme/triage/r11-roundend.md`, and this PR's delivery row naming the delta pass. Repairs at this head: the `## Red checks` section that `pr-contract` refused at 0aceafdc now names each red.

## Mutation proof

n/a: a prose record under `dev/programme/`, no executable line; `tests/closure.py select --diff $(git merge-base origin/main HEAD)` reads `MODE: SCOPED -- 0 script(s) run`.

## Null control

Final delta pass: each ruling's "on main" line is a `git grep`, `git ls-files`, `git log` or `git show` at 20d2f3a9e5; where a figure comes from an out-of-tree file it names the file and line (`seat-ledger.md` line numbers, `r11/proto/...`). Where a source's condition was not met the ruling stays DEFER (P842; carry 24 under P846), and where it was met it turns ACCEPT (P845 by P831's condition, P846 by P813's). `git diff --stat 8bbcf15343 HEAD` lists only `dev/programme/triage/r11-roundend.md`.

Each "on main" line in the file is a `git grep`, `git ls-files` or `git log` at its stated commit; where the searched name returned nothing, the ruling reports the seam open (P820, P822, P826, P829), and where it returned a hit the ruling reports it landed (P817, P819, P821, P822 carry 1). The deferred set is a rule's output: `jq '.groups[] | select(.resume.stage=="deferred")'` on the roster at 8d28d48e18 prints exactly the 13 groups P817 to P829 rule. `git diff --stat $(git merge-base origin/main HEAD)...HEAD` lists the triage file and the delivery row and nothing else.

## Figures

- Final delta pass, at origin/main 20d2f3a9e5: `python3 tools/audit/machinery_ratchet.py --measure` -> nonproduction_merges 404, target 406, merges_past_anchor 321; `python3 tools/audit/seat/loop_ledger.py` -> `k none (no countermeasure)`, hotfix share W50 5 of 64, W51 0 of 17.
- `git log --first-parent --since=2026-11-15 --format=%h origin/main -- <file> | wc -l` at 20d2f3a9e5: prepr.sh 19, bus.sh 10, mutation_table.py 7, stress.py 6, review_packet.py 5, review_strength.py 3, mutant_run.py 3, review_carry.py 1, ci-autofix.md 1.
- `gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` for `tests / mutation`: e531741484 failure 2026-12-19T08:57:53Z; 82fd691f54 success 10:52:53Z (P840, P843).
- `find r11/proto/carry-base-recheck/state -newermt 2026-12-12 -name '*.out' | xargs grep -h CLOSED-CANDIDATE | awk '{print $2,$3}' | sort -u | wc -l` -> 18, over 551 state files (P846).
- `git show --stat bc53152a0b` (#4255) lists `dev/audit/` and `dev/programme/` files only (the P816 correction).
- `gh pr list --state merged --search "merged:>=2026-12-18T12:13:00Z"` -> 13 pull requests; none names a proposal id in its body.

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


