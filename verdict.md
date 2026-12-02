Fix review: blocked df3794d76d14ac077c919dcd0bea96efa5834307 mutation-survivor: the previous round's M6 and M7 at optimizer.py:2079 still survive tests/features_inputs.py, and the exchange-failure reset is still absent

bus-nonce: rev4014-1796252637

Round 2. The previous round blocked head 8340cf737d (probe/rev-4014-rev4014- at e12e1da13b, nonce rev4014-1796235233). Since then the branch gained only f8b84ac7b0 (mutation-ledger pins) and the origin/main merge df3794d76d, so that block is unresolved. `review_carry.py 8340cf737d df3794d76d` prints FRESH-REVIEW, so this round was a full review; it confirms the block stands.

## Block

- The previous round's two mutants of the line that records the solve's fraction, `optimizer.py:2079` in `_combi_flux_exchange`'s `build`, both survive at this head. Each prints `ALL 12 FEATURE CHECKS (inputs) PASSED` (ev/round2_survivors.txt):
  - M6, call-site sign: `combi_dhw_fraction(draw_rates, -space_net, h.dt)`. At 8340cf737d this moved the harness day's published cost from 8.208 to 29.652.
  - M7, the first round's series kept instead of the settled one. At 8340cf737d this moved the published cost from 8.208 to 14.185.
  The "(forecast, solve)" check only bounds the fraction into (0, 1). Owed: a check that ties the recorded fraction to `heat_energy.combi_dhw_fraction` over the settled flux, recomputed independently of `build` (the harness's `exchange_fraction_shipped_flux` path), or that pins the harness day's 0.1240362561992311. Then show M6 and M7 killed.
- Also still owed: `_co_optimize`'s `except Exception` (`optimizer.py:4168`, `# pragma: no cover - defensive`) returns the pre-exchange plan without resetting `self._combi_dhw_fraction`. A raise after a `build` therefore publishes a fraction measured on a flux the plan does not have.

## Findings

none

## Friction

- The return ref `probe/rev-4014-rev4014-` already held the previous round's verdict, because both nonces share their first 8 characters. My parentless commit was rejected as non-fast-forward. I did not force-push over that verdict. Instead I pushed this verdict as a fast-forward child of e12e1da13b, so the ref's tip carries this round's tree and the previous round's record survives. Carry: dismissed: return-ref naming is the relay's, reported here for the orchestrator

## Evidence

- RESULT head: measured df3794d76d14ac077c919dcd0bea96efa5834307, the PR's live head at verdict time; merge base 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c (the body's figures cite 6aee1e5b92 as base; every figure re-derived at 7c9ffb609d reads identically).
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty; contract current.
- RESULT merge: `git merge-tree --write-tree origin/main df3794d7` exit 0, no conflict.
- RESULT mutation (step 1): beyond M6 and M7 above, 7 more reviewer mutants on the recount's production lines (settlement recount, forecast space_side, build recording, pending key, per-solve reset, inverted fraction, reason partition reading the recount), each alone on a `git archive` copy, judged by tests/features_inputs.py: 7 KILLED, 0 survivors (ev/mutants_head.txt). The five ledger pins in the diff name tests/features_inputs.py / tests/features.py killers consistent with this.
- RESULT harness (step 2): dev/audit/harnesses/r10_combi_tank.py exchange, the R10-COMBI-TANK harness (in tree since 133fe9d105; the PR extends it with the recount columns and separate-tank rows, so the extension is the fixer's): base harness on base tree reproduces section 0 (rounds 3, shortfall -1.030, dhw 23.492, cost 66.175, tap 7.830; null 0, 29.401, 5.327, 7.304, 7.830). Head harness, base tree vs head tree: only exchange_published_dhw_heating_cost 66.175 -> 8.208, fraction None -> 0.1240362561992311 (shipped-flux fraction identical), dhw_kwh_recounted 23.492 -> 2.914 move (and solve seconds). Re-derived by hand: 7.830 / (7.830 + 55.297) = 0.12404; 23.492 x 0.12404 = 2.914.
- RESULT null control (step 3): predicted_savings and predicted_cost repr-identical across trees on all four rows; dhw_heating_cost repr-identical on the combi zero-round row and both separate-tank rows (ev/harness_exchange_*.txt).
- RESULT claims (step 4): `tests/env_drift.py 7c9ffb609d --all` at the head: NO UNCLAIMED DRIFT, 56 scenarios; NO STALE FIXTURE, 56 fixtures. The five coord_* fixtures are claimed in claimed_drift.txt.
- RESULT version (step 5): VERSION, manifest.json and RELEASE_NOTES.md untouched in the three-dot diff.
- RESULT class (step 6): the body's rule `git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b\|dhw_share" -- custom_components/` run at the head: every hit is recounted in the diff (coordinator settlement 10088, ledger dhw/space lines, dhw_planner economics, optimizer 6032 log reads the recounted forecast) or dispositioned in the body as duty share by design (T6 partition 10136, _settle_interval_diag 1314, _interval_space_power 4977-5012, learner attribution readers 980/1012/1106/5235/9764, heat_energy internals). No open seam.
- RESULT ratchets: tests/structure.py STRUCTURE RATCHET PASSED (class_excess_loc and module_excess_loc re-recorded down); tests/features_inputs.py ALL 12 FEATURE CHECKS (inputs) PASSED in 20.6 s; archscore `score.py --diff 7c9ffb609d` dS +0.0000 NULL.
- RESULT raise (step 14): tests/ci_budgets.json script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 for the new seam script tests/features_inputs.py (absent at the merge base), under mandate 6893738184 as the body states. The three payments listed (features.py block refused by its freeze, an existing seam script refused by the home rule, a seam_pins entry raising the frozen manifest) are each a constraint of the features freeze; I found no payment that improves the code instead. The +2 is the same per-seam-script count prior seam scripts recorded.
- RESULT actuator (step 16): the diff adds no refusal on an actuator write.
- RESULT checks at verdict time: classify prints `WAIT df3794d76d14ac077c919dcd0bea96efa5834307 pending: gate red: none` for 36 minutes (ev/classify_poll.txt); required tests lanes still queued or in progress. Reds present: budget-raise-gate (the raise's approval) and tests / nightly-status, neither in the `merge_train.py owed-reds` set, so no `## Red checks` answer is owed.
