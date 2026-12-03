Part 2 re-dispatch of R11-CARRY-FIXER-CONTRACT: Carry 8 (r11-instr-mutation-proof, item 7da00127), fixer.md step 2's mutation proof through `mutant_run.py`'s `LINE_REVERT` operator and `--probe`.

The brief's carries, 0-based: Carry 0, Carry 1, Carry 2, Carry 3 and Carry 4 are implemented by pull request 4004 (merge fe561d0597) and Carry 5, Carry 6 and Carry 7 by pull request 4020 (merge d14f9888a4), each marked so in the brief and an ancestor of this head's merge base; none is rebuilt here.

**Policy.** `dev/governance/roles/fixer.md` is policy: this merges on the owner's approving review or under a mandate in force scoped to it.

**Carry 8.** Step 2 replaces "delete the fix's production line(s), run the closure, paste the failing check names, restore" with the fix's own revert: `mutant_run.py --probe --diff <base>...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd '<the killing check>'` on a line `--list` draws as `LINE_REVERT`, its `PROOF` line pasted, a `VACUOUS` line no proof. The by-hand route stays for what the probe cannot draw: a `HAND-OWED` revert and an added line (`LINE_REVERT` draws only a 1:1-modified line). The carry's proposed text spelled out rules A and B; they are named by the tool's own docstring (PROBE section) and its `VACUOUS <name> rule A|B: <why>` line, so the contract names the verdict only.

**Payment, inside the caps (no raise).** The step-2 `--list` command is named once (it was spelled out a second time three lines below); step 8's "A finder's instrument is keyed to its instance (#592)" is motivation for the rule beside it; the "Before you hand off" clause "a comment on this PR discharges none of it" restates `finding-propagation.md`'s "A comment is not propagation"; the budget-class paragraph is compressed with its facts kept (the two row groups, class not file, `coordinator.py` holds several, `CoordinatorContext` moves none of the first group). A shortened citation of `docs/decisions/0011-app-authored-identity.md` was tried and refused by `policy_lint.mjs`'s citation-presence pin, so it is restored.

## Head

`5473f252404b6923b84c103d960ffbd43b03e605` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4049.md`. The authored code head is `2755d906985828f852171d10b741791f57b56e4a`.

`87300c478d6eebc8bb5e46a47a2fc4c3e6dec970` merges origin/main `e5428f39dc` into the authored code head `2755d906985828f852171d10b741791f57b56e4a` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

2755d906985828f852171d10b741791f57b56e4a, merge base 2bccf085c19e7ea56403f848fe6a77a41edd8a39 (origin/main at 2026-12-03T11:16Z).

## Mutation proof

No check reads step 2's prose; the instrument the new text names is pinned by its own self-test: `python3 tools/audit/seat/mutant_run.py --self-test` runs the probe arms in `_revert_probe_checks` (`PROOF fix.py:6 LINE_REVERT`, `VACUOUS ten rule A`, `VACUOUS ten rule B` on an inert edit and on a red head, `SURVIVED ... no proof`, a `HAND-OWED` `--mutant` refused rc 2), 125 checks, 0 failed at this head. The payment is pinned by `policy_lint.mjs`'s budget: re-adding the one cut clause "and a comment on this PR discharges none of it" makes `node tools/policy/policy_lint.mjs` exit 1 with `ERROR [budgets] tools/audit/briefs/fixer.md: about 5227 tokens across its lines exceeds its cap of 5216 tokens`; restored, `TOTAL: 0 error(s)`, rc 0.

## Null control

`git show 2bccf085c1:dev/governance/roles/fixer.md | grep -c -E 'LINE_REVERT|--probe'` prints 0 at the merge base (the carry is not already landed, so it is not dismissed); `git grep -c -E 'LINE_REVERT|--probe' HEAD -- dev/governance/roles/fixer.md` prints 3 at the head. The merge base's step 2 reads "Record the mutation proof in the PR body: delete the fix's production line(s), run the closure, paste the failing check names, restore."

## Figures

- `node tools/policy/policy_lint.mjs --budgets`: fixer.md 313 of 315 lines, 5215 of 5216 tokens, both unchanged from the merge base; no cap raised.
- `python3 tests/closure.py select --diff 2bccf085c19e7ea56403f848fe6a77a41edd8a39`: `MODE: SCOPED -- 1 script(s) run, 37 scoped out`, `tests/entities.py`, run locally: `ALL 2856 ENTITY CHECKS PASSED`, rc 0.
- `python3 tools/audit/seat/mutant_run.py --self-test`: 125 checks, 0 failed.

## Approval

Awaiting the owner's approving review: `dev/governance/roles/fixer.md` is policy (merges on that review or under a mandate in force scoped to it).

## Red checks

none

## Forward-carry

none

## Friction

- fixer: stale: the dispatch's step ref `handoff-wip/r11-carry-fixer-contract-p2` held 63639140c5 (a BLOCKED commit of the merged part 2, pull request 4020), not an ancestor of a head cut from origin/main, so no step push could be a fast-forward and none was made; the ref is deleted after the body push as the brief directs. Carry: dismissed: a stale ref of a merged dispatch, removed by this seat's own cleanup step

