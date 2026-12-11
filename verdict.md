Design review: approve 5c457b7024af413bc38e100f41021cb09f72e78a

Delta review (round 2) of `git diff 2627c50df0 5c457b7024`, from a detached worktree at 5c457b7024. Code read at 45822d096a and the base d1adf2a413. The only full re-read is of the seam's moves since then: origin/main 9fcab2c0e8 and 1a856f0080 change no line naming `arm_through`, `_lowest_arm`, `_realize_joint`, `_shipped_and_received` or `_dhw_coil_wood_forecast`.

Prior verdict 2285a016 resolved:
1. Clamped install: resolved. W(S, D) is one helper that applies `_realize_joint` and then `_shipped_and_received`. Both are confirmed at 45822d096a:179-195 and :5981/:5984. The loop prices and converges at W, the invariant is stated against `_realize_joint`'s output, and `arm_through` makes no second joint call. That matches `_wf_pair`'s unique-joint rule (`_wf_one`, tests/features_model.py:1859 at the base). T5 carries a non-vacuity precondition (max |D~ - D| > 1e-3) and a mutation target (forecast at (S_k, D_k)). The clamped no-coil row is byte-identical.
2. Wood reading absent: resolved. The predicate is confirmed at dhw_planner.py:812 (45822d096a): `not p.dhw_coil_active or h.initial_state.wood_tank_temperature is None`. Row T6 runs with the bottom probe present and absent, is byte-identical to 45822d096a, and has a predicate mutation as its control. The pure row measures predicate stability. The top-only row (`top - 5.0`, so the loop runs) is enumerated.
3. The verdict's three fixer notes are in the tree as carries (coil-goldens, outer-plan-fields, withdrawal-rate).

Input from #4183 (zero-power-builds; BLOCKED f6d394e4, forced 0.0622 K / 5.8e-4 kW): the note rules the order. P2 is amended so the all-off arm prices its hot water at its own walk. The shape is the self-pricing loop, withdrawal when it does not converge, and "no zero-power build (:5909, :492) and no unadopted entry can be the published object on this arm". The forced row is the alternative it lost against. The pricing fix is not a predecessor. Its remainder, the descended arms' :5909/:492 rows (const-8, 1.5657 K at main), goes to the `_co_optimize` seam as the carry item zero-power-builds, out of P2's arm. The new carry item clamped-noncoil-pricing is routed beside it. P2 is not blocked on that seam.

Step 5: no other open design/* ref claims the seam. R11-OUTSIDE-HONEST-DHW-RUNS and R11-OUTSIDE-HONEST-STARTS-RUNS are merged (#3805). r11-outside-hybrid-source-p2 is merged (#4202, 9fcab2c0e8), and the note accounts for it. r11-d12-clamped-caps b14475995a leaves `_realize_joint` unchanged.
D12: the matrix is complete for the axes the arm reaches (coil present/absent/clamped, top/bottom probe cells, buffer, priced stops, combi, pins, zones, mixing valve, cooling), and every row has a named test.
Not run: proto/vacuous-probe. This is a design note with no code and no body; per design-review.md, rerun nothing.

Notes for the fixer (not revise points):
- Carry: R11-NIGHTLY-COLD-RANK (item wood-mean-cite): design.md cites external_heat.py:79-94 for `wood_mean_temperature`. At both d1adf2a413 and 45822d096a it is external_heat.py:47-63. The behaviour cited (None when top is None, `top - 5.0` with top only) holds. Cite the right lines in tests and in the body.
- Carry: R11-NIGHTLY-COLD-RANK (item two-tank-fallback): the T6 row rests on the note's claim that coordinator.py's two-tank reader falls back to the single-tank abstraction when the wood mean is None. This review did not open that reader. Confirm it at the merged base before the byte-identical assertion is treated as the null control.
- Open decision (named, not a revise point): the combi-off-ship carry asks for an orchestrator ruling before merge (`decision: orchestrator`). It does not block dispatch of the fixer. It gates P2's merge.
