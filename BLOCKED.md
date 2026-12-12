Question: Ruling (a) is built, and the `combi flux exchange` features block is green on all four kernels. But the same 0.05 K withdrawal also turns six `tests/features_plan.py` checks red: the approved design's T1, T1 with no buffer, T2 and T7, the combi-off-ship row `the all-off plan ships on the combi store's row alone`, and the branched-solve check. The ruled bound withdraws the all-off arm on fixtures where the descended arm that ships instead breaches by the same amount. Which applies?
(a1) Keep the absolute 0.05 K bound and re-cut those six checks to its outcome. That withdraws the coil arm on its own evidence fixtures, so the design's T1/T2/T7 forced-ship evidence becomes unreachable. It also ends combi-off-ship: the combi house ships main's plan again, predicted_cost 7.75.
(a2) Withdraw the all-off arm only where its shortfall exceeds the descended arm's by more than 0.05 K. This keeps the features.py combi block green (17.905 vs -1.013) but still withdraws T1 (0.576 vs 0.027), T2 (0.439 vs 0.382) and the combi house (25.944 vs 14.988).
(b) Something else the orchestrator names.
This seat rewrites none of the six checks: each pins approved design behaviour (fixer.md step 17: a departure is raised, not made).

Seat: fixer-r11-nightly-slow-lane-4183-coldrank-p2. Code head 8ea76fa8d1 (handoff/r11-nightly-slow-lane-4183-coldrank-p2).

Refusing command (run at the head, and at 2d37b8bd70, the fix before main's merge):
  PYTHONPATH=tests/hastub python3 tests/features_plan.py
Last lines:
  head 8ea76fa8d1: 6 of 226 FEATURE CHECKS (PLAN SEAM) FAILED
  2d37b8bd70 (no merge): 6 of 225 FEATURE CHECKS (PLAN SEAM) FAILED, the same six
  36958b84db (before the ruling): ALL 225 PASSED (previous seat)

Measured by a probe that wraps `optimizer._off_breaches_hot_water` under `dev/audit/harnesses/r11_nightly_cold_rank_p2.py section`. It prints `_dhw_shortfall_k(requirement, walk[4])` for every arm, in K:
  T1            off 0.5756  both 0.0270
  T1 no buffer  off 0.6055  both 0.6054
  T2            off 0.4386  both 0.3817
  T5            off 0.0209  both 0.4588  (the arm is kept)
  T6 x2         off 0.4385  both 0.4385  (T6 green; digests byte-identical)
  T7            off 0.5756  both 0.5756
  combi house (harness `combi`, 0 degC): off withdrawn; both 22.77 (14.988 K), both 17.82 (18.874 K); predicted_cost 7.75, as main
  features.py R10-COMBI-TANK-STORE: off 17.905, both -1.013 (previous seat); block now ALL 21 PASSED on SkylakeX/Haswell/Sandybridge/Nehalem

Done at this head: (a) is built (2d37b8bd70, then paid down in 698ebdb544); main dc0facbae7 is merged; claimed_drift.txt matches main byte-for-byte plus start_below_band under claims-for 10.4.0 (env_drift --all origin/main: NO UNCLAIMED DRIFT, 56 scenarios); structure ratchet green.
Carries body_push refused as CARRY-LANDED (the relay's to land on the roster): zero-power-builds, clamped-noncoil-pricing, combi-off-ship, combi-hot-water-breach.

---
Second stop: body_push.sh exited 4 (REFUSED CARRY-LANDED). Code head is now cc8d81e9c1 on handoff/r11-nightly-slow-lane-4183-coldrank-p2. Its last commit deletes eight STALE PIN killed_by files that ci_predict named; body_push's first run refused on them (REFUSED PREDICTOR).
Command: bash tools/audit/seat/body_push.sh r11-nightly-slow-lane-4183-coldrank-p2 BODY.md
Last lines:
  CARRY-MISSING R11-NIGHTLY-COLD-RANK body item d9f1fef7: not in its brief or carries: "- zero-power-builds: the descended arms' `optimizer.py` :5909 and :492 builds (line numbers at `4582"
  CARRY-MISSING R11-NIGHTLY-COLD-RANK body item b103712d: not in its brief or carries: "- clamped-noncoil-pricing: on a clamped install the descended arms' builds are priced at the unproje"
  CARRY-MISSING R11-NIGHTLY-COLD-RANK body item 70e83cf3: not in its brief or carries: '- combi-off-ship: the orchestrator ruling (ALLOW, mandate 6893738184; inbox message 1 on this topic)'
  CARRY-MISSING R11-NIGHTLY-COLD-RANK body item 4364e077: not in its brief or carries: '- combi-hot-water-breach: the all-off arm ships a combi plan 17.905 K under its own hot-water requir'
  CARRY-LANDED: 4 missing
  body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
  body_push: REFUSED CARRY-LANDED
  body_push: refused body kept at handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2-body 5d0dc95c82da50c019d7096b3e18d8ea63aa573a
