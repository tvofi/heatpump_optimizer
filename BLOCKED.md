# BLOCKED: fixer-r11-seam-cycle-reporting-p2

Question: R11-SEAM-cycle-reporting (PR #3845, head `2eaf6b1d29`) is not on main, and this part's brief has its branch start from that merge. The work is built and verified on #3845's head. Hand it off stacked on #3845 now, or hold the handoff until #3845 merges and this branch has merged main and re-run `tools/pr/prepr.sh`?

State at `43d38efbc7646cb7426bd8f0c2f24a023acd84e8` (this ref's parent commit), origin/main `4c44f71788`:

- Built: the part F port and roster carries 0 to 6 per `design/r11-seam-cycle-reporting-p2` `7f7d3254b5`, and 23 of the 26 D3 pins (3 are non-findings, with evidence in the body).
- Not handed off: no push to `handoff/r11-seam-cycle-reporting-p2` or `handoff-body/r11-seam-cycle-reporting-p2`. The body draft is `BODY.md` on `handoff-wip/r11-seam-cycle-reporting-p2-body`.
- Why a handoff now is not clean: three-dot against origin/main the branch carries #3845's diff. `tests/closure.py select --diff $(git merge-base origin/main HEAD)` reads `MODE: FULL` from #3845's `tests/case_closures.json`; `tools/pr/ci_predict.py` reads 36 `merge-subject-pr` refusals from #3845's merge commits; `policy_lint.mjs --pr-body` asks for answers to reds that are not this diff's (`codeql / Analyze (python)`, `tests / closures`).
- Measured against #3845's head instead (`--diff 2eaf6b1d29`): the 30 scripts `scope.run` names exit 0 (`tests/stress.py` left to CI); `python3 tests/structure.py` breaches no row; `python3 dev/audit/harnesses/r11_cycle_p2_mutants.py` reads 14 mutants, none surviving, both nulls clean; `mutant_run.py --path custom_components` over every added line exits 0 with no survivor; `mutation_table.py --pin-killed` in a scratch worktree kills all 54 added sites.
- `git merge-tree --write-tree origin/main HEAD` reports no conflict.
- `PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1 tools/pr/prepr.sh <body>` exits 1 on two things besides the above: the `last_sweep` carry to R11-SEAM-learners is not on the roster yet (the relay's fold, as the brief's CARRY-LANDED arm describes), and the body's reds.

Needs the owner, whichever way the question goes:

- `dev/governance/dimensions/D15.md` step 5 gains the line naming the trace (owner ruling S4), and its cap in `dev/governance/config/policy_budgets.json` goes 824 -> 832 tokens. The file sat at its cap; three shorter wordings each measured 830. Policy: it merges only on the owner's approving review, and `budget-raise-gate` is red until then.
- `Architecture score: dS -0.0011 WORSENS` (`coord_footprint` 2529 -> 2531): the minute sampler's two statements in `debugger.async_setup_debugger`, explained in the body.

Open against the approved note, in the body: the view reads `DrawRange.as_dict()` rather than an extracted builder (`class_excess_loc` is at budget and `DrawRange` at the class limit); `last_sweep` exists only on `fix/r11-seam-learners-p2`, so carry 5's reader reads nothing until that lands; `tests/nightly_ha.py`'s A16 change was not run against a Home Assistant image.
