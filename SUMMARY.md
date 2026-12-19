STATUS: FINAL

# R12 pre-intake judge, D17 (feature behaviour), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Input: r12pre/find/D17-k1 (16 findings), -k2 (7), -k3 (11) = 34; verifiers r12pre/verify/D17-L1, -L2, -L3 voted confirm on all 34 (refute 0, void 0).
Cross-dimension dedupe against already-judged r12pre/judge/D5, D8, D15 (no issues), D16: no D17 finding duplicates one of their issues. Nearest neighbours checked: D16 "Both step's hot-water leg ..." (duty_legs minimum-leg rule) differs from D17-k1-B4 (the hot-water lease runs on the plan step's duty before the split); D5 "docs/configuration.md puts fields on screens that lack them" differs from D17-k2-3 (fields absent from the setup Pre-fill page).

## Rulings
- real: 33; duplicate: 1 (D17-k3-3 -> D17-k2-7, same clamp-before-night-offset mechanism and the same get_temp_bounds perturbation); void: 0.
- Security/privacy dropped: 0.
- Issues: 32. One group: D17-k1-C1 + D17-k2-7 (one owning seam, away.solve_bands' ECONOMY_ABSOLUTE_FLOOR clamp, and one fix: widen the final per-step floor with min(floor, max(15, floor - by))).
- Severity: high 2, medium 14, low 16. Cuts from the finder: k1-B4 high->medium, k3-8 high->medium, k1-D3, k1-E4, k2-1, k2-5, k2-6, k3-1, k3-6 medium->low. stop_rule_class hygiene: k1-A2, k2-1, k2-3, k3-4, k3-5 (doc-side or dead guard); the rest bug.

## Judge measurement (box: 4 CPUs, load1 0.48-0.98, thread_factor 1.000-1.001)
No finding was refuted or voided, so no re-run was mandatory; the judge spot-checked 8 harnesses in both readings, all reproduced and moved in the stated direction:
k1-C1 (+3.668 K -> -0.210 K), k2-7 (night bound 14.50 -> 15.00; 32/39 -> 1/5), k3-3 (144 -> 0), k3-7 (0 -> 8), k1-B4 (173 -> 91 min), k1-D1 (8/8 -> 0/8), k2-1 (28 -> 0), k3-8 (1 -> 0 with dt_util frozen at 10:07 UTC; the finder harness is clock-dependent and reads 0/0 at hours whose current step is not a space step, which re-verification must pin).

## Notes carried into issue bodies
- k1-A2: behaviour changed deliberately in e6d4c4e0bf; the doc line is the stale side.
- k2-1: code matches docs/configuration.md:87; strings.json help contradicts it; the night-sun physics is D2's question.
- k1-E2: the suggested FACTORY_KEPT addition is incomplete for the combi tank (buffer volume also resets).
- k1-E4: key presence is the two-zone trigger under auto; a fix must not flip preset-derived single-zone houses.

Outputs: JUDGE.json (34 rulings), issues.jsonl (32 issues).
