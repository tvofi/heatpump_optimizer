Fix review: blocked 5e12e61e4551b4e9b465b376b5848ce1b345738a ci-red: tests / mutation red at the head and mutation-pins inconclusive on a tests/stress.py baseline red, so gate is red; code review found no defect

bus-nonce: 46111abe5573269efb895b773cc456a1

## Block

`merge_train.py classify 5e12e61e45 --pr 4037` exited 1: `RED 5e12e61e4551b4e9b465b376b5848ce1b345738a pending: none red: gate` (ev/classify.txt). The gate job (144047607109) reports `FAIL tests / mutation: failure (this run)`. `tests / mutation` (job 144011504865, an owed red) prints `MUTATION TABLE REFUSED -- 1107 unpinned site(s) against 1104 ..., 3 of them added by this diff`. The pin job `tests / mutation-pins (1)` (144012147997) drove those 3 sites and ended `MUTATION TABLE INCONCLUSIVE`: `baseline tests/stress.py: rc=1 failed=1` at `shoulder/tariff+pv+cycle used 6199 ms of CPU = 276x the 22.5 ms reference (budget 268x)`. Nothing was pinned and the head did not move.

The stress red does not reproduce as this diff's regression. I ran `PYTHONPATH=tests/hastub python3 tests/stress.py` at the base 7c9ffb609d and at the head on this host, both ends side by side, so the two runs shared the CPU (ev/stress_wtb.txt, ev/stress_wt.txt):
- That scenario took 11317 ms (237.8x) at the base and 10701 ms (169.4x) at the head.
- The whole sweep's solver CPU was 133.9 s at the base and 135.1 s at the head.
- Each end failed one different machine-relative check: the base failed the report-cost check, the head failed the sweep ratio (53.79x over 52.44x).

I read it as runner variance in a machine-relative CPU check. The code, tests and harness review below found no defect.

What unblocks it: a conclusive `mutation-pins` re-run at this head that pins the 3 added sites, then a green classify. The head is then unchanged, and this review's evidence stands for it.

## Verdict

Round 1 of review for #4037 (R11-SEAM-solver-coopt), at head 5e12e61e4551b4e9b465b376b5848ce1b345738a. The body measured head 02dde25a95; `review_carry.py 02dde25a95 5e12e61e45` prints CARRY: the one later commit is the `ci: pin killed mutants` bot commit, which adds ledger pins only (ev/review_carry.txt). Policy is current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT merge: `git merge-tree --write-tree origin/main 5e12e61e45` exits 0 (ev/merge_tree.txt). Merge base 7c9ffb609d.
- RESULT plan seam at head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py`, ALL 101 FEATURE CHECKS (PLAN SEAM) PASSED (ev/features_plan_head.txt).
- RESULT finder's harness (step 2): `dev/audit/harnesses/r11_honest_starts_runs.py scan`, Haswell kernel (OPENBLAS_CORETYPE pinned by cloud-setup), `OPENBLAS_NUM_THREADS=1`. At the base 7c9ffb609d with the head's harness file: duty-cycle 2 of 13 [-3,-2], largest 0.0608; modulating clamped 6 of 13 [-8,-6,-5,-1,0,2], largest 0.1018. At the head: 0 of 13 on both installs. Null (empty pair) 0 of 13 at both ends (ev/scan_wtb.txt, ev/scan_wt.txt). This matches the body's Haswell row. I did not run the other three kernels.
- RESULT reviewer mutants (step 1): these are my own 8 mutants, separate from the fixer's spec, run with `mutant_run.py --spec` against tests/features_plan.py (ev/mutants_reviewer_spec.json, ev/mutants_reviewer.txt). NULL survived. All 8 were killed: no entry restore in `_lowest_arm`, no winner restore, winner taken without `_better_objective`, the operand/unpriced reuse slices swapped, the reuse handing both relaxed plans, the flag dropping its `dhw_pins` conjunct, the branch loop running only the unpriced arm, and running only the operand arm.
- RESULT state leak (step 6): in optimizer.py the solve path writes only two instance attributes, `_space_avail` and `_dhw_requirement` (grep of `self._x =` / `opt._x =` writers). `_lowest_arm` restores both before each arm and sets them to the winner's at the end, so a losing arm leaves no state behind. A branch whose first stage call never appends to `first` (an early return or a caught failure) does not branch, so it falls back to today's path.
- RESULT step 4/5: VERSION, manifest.json, RELEASE_NOTES.md and both claim files are untouched three-dot. The body reports `env_drift.py` as NO UNCLAIMED DRIFT. I did not re-run that, because the claim files are untouched and no fixture prices a stop.
- RESULT step 14 (structure): `tests/structure_budgets.json` only falls, three-dot from 7c9ffb609d: class_excess_loc 17053 -> 17043, module_excess_loc 21803 -> 21801, and nothing raised. The body quotes module_excess_loc 21808 -> 21806, measured at 95e30c6d40; the tree's three-dot figures differ because main moved, and both are decreases. I judge the payments sound. `weekdays_before_steps` moves to the module that owns weekly-window and day-override parsing, and it has no caller outside optimizer.py. The arm loop sits at module level beside `_relaxed_plans`, following the same free-function-on-opt pattern. I did not re-run archscore; the body's line is `Architecture score: dS +0.0000`.
- RESULT step 15: `_better_objective` is now typed `Any` and arm results are `SimpleNamespace`, which is looser typing than `OptimizationResult`. The typing lane is green. Judged no breach.
- RESULT step 10: the forward-carry is present in the R11-OUTSIDE-HYBRID-SOURCE and R11-OWNER-WOOD-COST-SAVING briefs on origin/handoff/audit-r11-roster at 8fe7e718a2, with its control (the `the branched solve scores the operand and the unpriced arm exactly as each runs alone` check).
- RESULT step 16: the diff adds no actuator-write refusal.
- Not re-derived: the cost table (`coopt` mode CPU s/cycle and the Pi x5 figures). The scan wall time on this host was 7m13 at the base and 9m10 at the head for the whole harness, which is consistent with the stated added first-solve cost but is not the body's rule.
- CI: see `## Block`. `tests / nightly-status` is red but is not in the owed-reds set (`merge_train.py owed-reds`: tests / mutation, tests / typing, validate / validate-hacs), so it is not owed an answer.

## Red checks

- `tests / mutation`: answered in the body's `## Red checks`, which predicts unpinned added sites and expects mutation-autofix to pin them, with prepr.sh step 6d as the cheaper detector. The pins did not land, because the pin driver's tests/stress.py baseline was red on runner CPU variance (see `## Block`); the body does not name that cause.
