Design review: approve eba2f64b5f0a36f0f298794d39e7a6fe816a2d54

Round 4, a fresh re-cut after the third revise (1ea63b2694, of da1848617a). I reviewed design.md at eba2f64b5f from a detached worktree. I read the code at 53a7d0b2c4, the base the note names and origin/main's tip. optimizer.py, dhw_planner.py and tests/features.py are byte-identical to da79d963bd there.

Ruling quoted for P2, as the routed decision requires (design.md:5; Carry 2 of the brief): "split it. P1 is the minimal shape that unblocks #4183 (critical path). P2 runs after P1 merges, on the same seam, one after the other. An open point the minimal shape cannot close becomes a named carry (design-review.md)." With that, a P2 fixer may be dispatched once P1 merges. No decision is still open.

Status of 1ea63b2694's revise points:
- Point 1 (zero-power builds): closed. The site table (design.md:28-35) lists every `_dhw_build(` call at the base: optimizer.py:490/492, 2077, 4174 and 5888. `git grep` finds no others, and no other `_dhw_coil_wood_forecast(h)` caller besides :492 and :5889. Each row says what (a) requires and gives a prediction at main. Its paths match the code:
  - :4171 returns with the entry requirement still set.
  - :4180 returns the entry schedule with the replan's requirement kept.
  - :4189-4192 returns the entry schedule with the replan's requirement left in place.
  - :522 sets the switch build's requirement.
  The note names the red rows as a production gap with an owner (design.md:37, item zero-power-builds). It drops the solved-space filter instead of keeping it. The filter is at tests/features.py:17729; the note is right, and 1ea63b2694's ":17716" was wrong.
- Point 2 (within-arm match): closed. B is matched by identity through `_realize_joint`, which is a module global at optimizer.py:481 and :5962. Q is matched by identity on `shipped.kept[1]`. `_build_dhw_requirements` builds a new `np.maximum` array for each call, and `_arm_state` (optimizer.py:2136-2153) restores the entry tuple between arms. Step 4's allclose(Q, B, 1e-4) is production's own adoption test at :4180, and it compares one fixed pair. R2 is the entry-and-same-arm fixture that was asked for, with a B-only control that moves under it.
- Closed findings of 611e5b47 and 451c9557 stay closed: both checks pair through one function (design.md:19-24), and the hand-built records and mutation rows are kept (:44-54).

Steps 1-6:
- Seam: P1 is tests-only. It wraps `_lowest_arm` as the module global that optimizer.py:5983 calls. Check 2's during-build window works because each build makes exactly one `_dhw_planner_draws` call (dhw_planner.py:907, via `_dhw_window_floors`).
- Freeze: the move follows tests/entities.py:46586 "tests/features.py is frozen in place".
- P2 stays in optimizer.py `_lowest_arm`/`_solve_space`.
- Shape: every behaviour P2 changes is D0-s3-02/#4183's.
- Siblings: design/R11-SEAM-solver-coopt is landed (`_lowest_arm` is at the base). R11-DHW-CANDIDATE-STAGE (e71dd640e2) and r11-hotfix-solve-cost (344738bb57) claim neither `_lowest_arm` nor the coil-wood block. r11-owner-features-split, R11-SEAM-tests, R11-SEAM-cycle-solve and r11-d12-wood-plant name none of these symbols.
- Evidence: the null control is stated per path. R3 and R4 show the detector failing on the defect, and R1 and R2 carry the controls. P2's forced run fails at #4183's head (design.md:71). Carry 0's drift handling is in P2 step 0.
- D12: P1 touches no custom_components/** line. P2's matrix is present (design.md:75-85).
- Cost fits the group.
- vacuous_probe.py: not run. There is no code at this SHA (role: rerun nothing).

Notes for the fixer:
- P2 step 6 names only the :492 build as a stop. The all-off arm also runs `_co_optimize`, so it can publish through :4171 or :4189-4192, and design.md:32-33 predicts both of those red. The step-6 stop covers all three red rows, with the per-kernel gap and the published site printed. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)
- The :4171 row predicts check 1 red on wood. Separate a pricing defect from a wood-only gap: if the entry build credits raw draws at its zero-power wood (check 2 within cap), say so in the body rather than treating it as a credited-draw defect. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)
- P1's receiving script is "expected tests/features_plan.py" (design.md:17). Run features_freeze.py's `home()` on the block and use the file it names, not the expectation. Carry: R11-NIGHTLY-COLD-RANK (item p1-home)

Seat token count: not reported by this harness.
