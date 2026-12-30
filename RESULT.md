VERDICT: DONE

# fix-r12-coverage-deadline

Code head: 4933e039 on this ref (25912934516, then e58e20cb = governance push timeout, then 4933e039 = coverage numbers). e58e20cb is also the head of handoff-wip/r12-late-coverage-deadline-2. No pull request.

## Judgement of 25912934516
- Coverage base 80, ceiling 130: TOO LOW for a slow runner. Corrected to base 100, ceiling 180, fallback 140, job limit 135 -> 190.
- Closures 210: left. Not measured here; the quoted runs (82, 87, 113, 144 min) leave 46 % over the worst.
- PR self-tests 75: left. Not measured here (quoted 43 of the old 45).

## Times, seconds per script
Columns: job 162938571091 (84f71d78, probe 24.3, passed, 61.9 min); 163023682924 (8d240c4f, 38.8, cancelled at 92.5 min); 163107881265 (1e387fe8, 25.7, deadline 70 min); 163460047107 (dfbf8029, 24.4, deadline 66 min); cloud box at d3371c25c8 (probe 32.1 before, 33.6 after, 4 lanes). "-" = not finished or not run; "*" = exit 1.

| script | 84f71d78 | 8d240c4f | 1e387fe8 | dfbf8029 | cloud preview |
|---|---|---|---|---|---|
| assistant | 11 | 19 | 40 | 34 | 32 |
| block_duty | 42 | 81 | 46 | 43 | 35 |
| boost_drift_replay | 306 | 563 | - | 277 | 385 |
| boost_duration | 1 | 2 | 1 | 1 | 1 |
| class_ratchet | 258 | 461 | 319 | 262 | 232 |
| config_flow_steps | 128* | 237 | 189 | 164 | 152* |
| cycle_lane | 254 | 465 | 358 | 243 | 266 |
| debug_collect | 4 | 7 | 4 | 3 | 4 |
| deployment_shape | 5 | 10 | 7 | 10 | 17 |
| doc_claims | 690 | 1353 | 1109* | 669 | 713 |
| entities | 2789* | - | - | - | 2839* |
| features | 2665* | 5278 | 3352 | 2665 | 1228* |
| features_actuation | 463 | 936 | 585 | 456 | 416 |
| features_cycle | 14 | 29 | 18 | 15 | 12 |
| features_dhw | 716 | 1536 | 862 | 721 | 206 |
| features_inputs | 191 | 389 | 233 | 193 | 13* |
| features_model | 730* | 1519 | 1175* | 738 | 523* |
| features_plan | 1140* | 2328* | - | 3095 | 3* |
| features_surface | 282 | 542 | 422 | 321 | 242* |
| finite_boundary | 425 | 749 | - | 422 | 392 |
| frontend | 0 | 0 | - | 1 | 0 |
| golden | 286* | 564* | - | 242* | 298* |
| guard_pins | 52 | 93 | 58 | 51 | 64* |
| ha_contract | 1 | 1 | 0 | 0 | 0 |
| manual_plan | 30 | 57 | 35 | 32 | 29 |
| open_meteo | 0 | 1 | 1 | 0 | 1 |
| plan_view | 5 | 8 | 5 | 4 | 5 |
| setup_check | - | - | 159 | 144 | 121 |
| solar_alignment | 1 | 2 | 1 | 2 | 1 |
| structure | 155 | 281 | 184 | 160 | 135* |
| typing_ruler | 0 | 1 | 1 | 1 | 34* |
| wood_advisor | 2 | 2 | 1 | 1 | 1 |

Missing at the deadline: dfbf8029: entities only. 1e387fe8: entities, features_plan, finite_boundary, boost_drift_replay, frontend, golden.

Cloud run total: 3279 s (54.6 min). It is a LOWER BOUND, not the coming code's time: at d3371c25c8 features_plan and features_inputs stop early (AttributeError, a SimpleNamespace in the harness has no one_store / combi_heat_stop_c, raised in pump_arbiter.py), and the ratchet on that measurement shows 22 modules below the 95 % floor. Whoever carries that code needs to look at this before the tag; it is not a timeout matter.

## Estimate for the coming code
A list-scheduling model of the 4 lanes (plan order on a miss) reproduces job 162938571091: 61.8 min against 61.9 measured. Per script it takes the larger of the dfbf8029 job and the cloud run scaled by probe; the slow case multiplies by the per-script 8d240c4f / 84f71d78 ratio (median 1.93, against a probe ratio of 1.60, so slow runners scale worse than the probe says).

| | fast runner (probe 24) | slow runner (probe 38.8) |
|---|---|---|
| plan order (what a miss does) | 81 min | 157 min |
| longest first (not implemented) | 58 min | 114 min |
| deadline at base 80 / ceiling 130 | 88 min | 130 min |
| deadline at base 100 / ceiling 180 | 110 min | 176 min |

Expected time of the final run on a slow runner: about 157 minutes in the measure step, plus about 2 minutes of setup, under the new job limit of 190.

Not covered: on attempt 1 of a PR or dispatch run a probe over 35 s still fails fast for one retry (unchanged).

## Question 2: reuse
No stored entry should have been used by the runs that hit the deadline; nothing was rejected by the trust check.
- Every run was a plain cache miss on the restore key.
- 1e387fe8 looked for d3641977's entry. It was saved, under another key hash (tools/coverage/coverage_tree.sh changed since), so a miss by design.
- dfbf8029 looked for 5f85c2f1's entry. That push stood down and, having missed itself, carried nothing forward.
- 84f71d78's entry existed, but `closure.py select --diff 84f71d78` at both 1e387fe8 and dfbf8029 says MODE: FULL (tests/run.sh changed), so it could have reused nothing. So no reuse repair was made.

Weaknesses seen, not repaired (outside this job's numbers):
- tools/ci/prelude.py push_range skips a run whose conclusion is cancelled, although its coverage job may have succeeded and saved (84f71d78).
- A push that stands down on a miss, or one whose coverage step times out, still becomes the next range base with no entry, so misses chain.
- On a miss there is no walls.tsv, so lanes run in plan order, not longest first. Ordering longest first would fit the slow case inside the old 130.

## Does gate count instrument-self-tests on a push?
No. REQUIRED["push"] in tools/ci/gate.py (line 98) does not hold it; its self-test says so (line 632-633: the machinery names that are not push-required are exactly ["governance / instrument-self-tests"]), and the push summary prints it under "machinery (report-only, never gating)" (line 325).

## Checks (return code, last line), at the final tree
- python3 -I tools/ci/selftest_scope.py --self-test: 0, 188 checks, 0 failed
- python3 -I tools/ci/selftest_scope.py static: 0, 145 gated step(s), 0 problem(s)
- python3 -I tools/policy/agreement_py.py --self-test: 0, 7 checks, 0 failed
- python3 -I tools/ci/prelude.py --self-test: 0, 181 checks, 0 failed
- python3 -I tools/ci/shards.py --self-test: 0, 28 checks, 0 failed
- python3 -I tools/ci/gate.py --self-test: 0, 180 checks, 0 failed
- node tools/policy/policy_lint.mjs: 0, FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes
- python3 tests/host_probe.py --self-test: 0, HOST PROBE SELF-TEST PASSED
- PYTHONPATH=tests/hastub python3 tests/entities.py: 0, ALL 3497 ENTITY CHECKS PASSED
The red-history part of the body lint was not read in this box. No prepr.sh run: no pull request.
