Fix review: blocked 02dde25a955672e11622d68d8fc84fa05e21699c tests: optimizer.py:4604 repairs_caps survives the BOOLOP mutant; a capped non-throttling install silently loses the branch

bus-nonce: c1ec050b819c5b988bcf7fb7b1410ecc

Re-fire of the round-1 review, whose verdict (probe/rev-4037-rev4037-, tip 45f96b51e1b6) went unrelayed because its nonce was malformed. That verdict reviewed this same head, 02dde25a955672e11622d68d8fc84fa05e21699c, and the PR head is still that SHA. `git diff <reviewed head> <this head>` is therefore empty and no prior finding has been resolved. `git merge-tree --write-tree origin/main 02dde25a955672e11622d68d8fc84fa05e21699c` exits 0.

## Block

- `repairs_caps = power_caps is not None and throttling` (custom_components/heatpump_optimizer/optimizer.py:4604) gates the fix's branch, and no test pins its `throttling` conjunct. `_build_space_power_caps` builds `power_caps` on a non-throttling install whenever `power_caps_extra`, `space_blocked` or an Off window is set. On such an install a mutant turns the branch off and ships the base plan, and the suite stays green. I re-ran this at this head: with CI's BOOLOP mutant at 4604 (`power_caps is not None or throttling`), `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints ALL 101 FEATURE CHECKS (PLAN SEAM) PASSED, rc=0 (ev/mut_M10_boolop_4604_refire.txt, ev/mut_M10.diff). The prior review also showed that M7 (`repairs_caps = power_caps is not None`) survives the full `tests/features.py`, and it measured the mutant as non-equivalent: on a capped non-throttling install the duty-cycle objective goes from 31.41932215906225 to 31.480083353859808 (see ev/prior_verdict.md).
- Owed: an on-side cell in tests/features_plan.py that pins the branch on a capped, non-throttling install, for example with `_build_space_power_caps` patched to `(False, np.full(n, 5.5), None)`. On the first solve it must assert flag `[True]`, and the published objective must be at most each arm's. It must kill M7 and M10 and pass at the head. Also correct the body's Unpinned-sites line for `optimizer.py:4604 BOOLOP`: the check it names does not kill that mutant.

## Findings

- Residual: the forward-carry (arm ranking and publish read one objective) is not yet in R11-OUTSIDE-HYBRID-SOURCE's or R11-OWNER-WOOD-COST-SAVING's `brief` on origin/handoff/audit-r11-roster. The body routes it through the relay's carry fold at merge, so confirm it on the next round's head. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT head unchanged: the PR API reports head 02dde25a955672e11622d68d8fc84fa05e21699c, state open, which is the prior verdict's reviewed head (ev/HEAD.txt).
- RESULT M10 re-run at this head, in a detached worktree with one replacement at line 4604: SURVIVED, 101/101 pass (ev/mut_M10_boolop_4604_refire.txt).
- RESULT carried from the prior review at this same head, which this re-fire did not re-take: M1-M6, M8 and M9 KILLED; both ends of features_plan reproduce the body's four failing base checks and figures; the finder's scan on Haswell reads base 2/13 and 6/13, head 0/13, null 0/13; STRUCTURE RATCHET PASSED; `Architecture score: dS +0.0000 NULL`; VERSION, the manifest, release notes and claim files are untouched (ev/prior_verdict.md).
- RESULT CI: `merge_train.py classify 02dde25a955672e11622d68d8fc84fa05e21699c --pr 4037` prints `WAIT ... pending: gate red: none` (rc=3; ev/ci_classify.txt). The block does not depend on CI.
