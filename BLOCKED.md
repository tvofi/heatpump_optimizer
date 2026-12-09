Question: the ruling #4197's stop asked (refs b326cbcf0e, BLOCKED.md) is still unanswered, and every carry of this group waits on it. Rule one of: (A) a raise of `tests/replay.py` COST_BUDGETS owner-2026-10-30-away cpu_ratio (589.6842 at main), so the DHW path's first space multi-start may carry the two thermostat-anchored low-energy seeds (7 starts against main's 5); or (B) D0-s1-01 recorded as an accepted residual of the multi-start at main's five-start set, the flat-fee finding (carry 1) and the B-seed-set residuals (carry 2) dropped with it. The `stress.py` budget ruling (carry 3) is the same question.

Seat: fixer-r11-d0-solver-basins-p2, group R11-D0-SOLVER-BASINS-P2. Base measured: origin/main 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab, Haswell (OPENBLAS_CORETYPE pinned by cloud-setup.sh). No production code written, so no handoff/ head and no PR body are pushed: a PR with an empty diff would carry nothing to review.

Refusing condition: carry 0's precondition ("a sixth start costs about 2x per replay solve ... so it needs a cheaper descent per added seed or a raise ruled first"). There is no raise ruling: `grep -n -i -E "D0-s1-01|basin|owner-2026-10-30" dev/programme/RULINGS.md` prints nothing at 84b68dc994, and #4197's reviews and comments hold only hpo-approver's approval. At 0f62c9d2cc, #4197's stop measured truncated-descent screening (K in {5,10,20}) and iterated polish, and neither reached the winning basins. Main's optimizer.py seed set has not changed since: its last commit is e24e544f06, an ancestor of that base. `git diff 0f62c9d2cc 84b68dc994 -- custom_components/heatpump_optimizer/optimizer.py` shows no change to `_space_only_starts` or the DHW `_solve_space` starts, so those results still hold.

## Re-measurement at the merge base (carry 0)
Command: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells` at 84b68dc994, exit 0, 64 ROW lines. The finder's cells:

    ROW optimizer.py/winter_typical/twozone-dhw-24h ncand0=5 f0=88.534453 gap0=1.042970 obj=88.534453 cpu=1.6
    ROW optimizer.py/winter_moderate/twozone-dhw-24h ncand0=5 f0=107.087218 gap0=1.065986 obj=107.087218 cpu=2.2

f0 at both cells equals #4197's shipped figure to every printed digit (88.534453, 107.087218). #4197's probe put the thermostat-anchored seeds 0.758088 and 0.230915 lower at these cells, so the finder gaps stand. Null control: the same harness's other DHW cells read gap0 within 1e-5 of zero where #4197's probe found no better seed (for example optimizer.py/winter_moderate/dhw-24h and dhw-6h, gap0=0.000000). A reading that had moved would differ there.

## Carry 4 (two-descent solve above one arm alone)
`_lowest_arm` (optimizer.py, R11-SEAM-solver-coopt) now ships the lower of the both arm and each arm alone, but only when `branch_descents` is set. I did not re-run the scan that produced r11-repair-3805's figures (both 43.2343 against operand 42.8717): its instrument is not in the tree. So whether the carry still holds on the non-branch days is unmeasured. It is not dropped, it waits with this stop.
