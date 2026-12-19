STATUS: FINAL
# D16 verifier, lens 2 of 3 (V2 independent), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Input: `r12pre/find/D16-k1` (3 findings), `-k2` (11) and `-k3` (5), so 19 findings in all. Each was run in a detached worktree at the baseline, with the finder harnesses overlaid at the paths their headers name.

For each finding:
- **Finder harness re-run.** The finder's harness was re-run unperturbed, under the finder's own perturbation and with its null control. All three readings are quoted in `verdicts.jsonl` under `finder_rerun`.
- **Independent measure (lens 2).** A harness written here, with its own metric definition and a plan-indexed oracle. Nothing in the oracle uses `desired`, `step_duty` or `_step_kw`. It was run on the unedited tree and under a perturbation of our own choosing, which was reverted afterwards. These results are under `independent`.
- **Test-gap check.** This is verifier step 4.

All runs were taken with load1 between 0.3 and 1.4 on 4 cores, thread_factor 1.000. The readings are counts or simulated quantities, so CPU contention does not affect them.

## Verdicts

| verdict | count |
|---|---|
| confirm | 19 |
| refute | 0 |
| void | 0 |

Security or privacy findings dropped: 0.

Every finder reading reproduced, and every finder harness moved under its own perturbation, so none is void. Every independent harness also showed the effect on the unedited tree and read 0, or the booked value, under our perturbation.

## Severity votes that differ from the finder's
- **D16-k1-2: medium → low.** The planner prices the same `_with_minimums` result on the same arrays, so the plan already accounts for whichever outcome the float gives. The cost is about 5 min of heating per affected step.
- **D16-k2-3: medium → low.** The case is reachable only through a plan/pump mismatch or an install with no mode reading. When it happens the tank is near set-point.
- **D16-k2-6: medium → low.** The value left on the pump is the previous solve's frequency for the same step, and it stays at most until the step ends.
- **D16-k2-11: medium → low.** The minimum run fixes the compressor time either way. The defect sends that energy into an unbooked tank charge.
- **Kept as filed:** k1-1, k1-3, k2-1, k2-2, k2-4, k2-8, k2-9, k3-1, k3-2, k3-3, k3-4. The severity votes on k2-5, k2-7, k2-10 and k3-5 equal what the finder filed. k2-4 is confirmed at medium, with a narrower scope (see Scope notes).

## Duplicates (one defect each, both ids confirmed)
- **k1-1 and k3-1.** A cycle that fails in its reads never reaches `off_restore.async_cycle`'s stale pass, whose only stale caller is `coordinator.py` `_apply_action`.
  - Independent reading: 3 of 3 entities stay off baseline, with 3 keys still armed, under both triggers. With the hand-back added to `_async_update_data`'s `finally`, the reading is 0.
  - Caveat: the frost hold (on by default) keeps the supply switch on. The frequency and valve still stay off baseline.
- **k1-3 and k3-4.** `heat_curve.py` registers both consumers without `stale=True`.
  - Independent reading: 6 of 6 displace channels stay displaced, while the frequency and valve return to baseline. With `stale=True` the reading is 0.
- **k1-2 and k2-9.** They share the 5.0/10.0-minute boundary float in `duty_legs.py:224/226`.
  - k2-9 has a second, separate cause: `duty_switch._kept_minutes` measures from `now`.
  - Independent reading, on minute-tick timing: 5 of 7 arms get 0 s of hot water and 2 of 7 get the whole step. Fixing only the float leaves 5 arms at 0 s. Fixing only the "judge from now" cause leaves 1 at 0 s. Both fixes together leave 0 arms at 0 s.

## Scope notes for the judge
- **k2-2.** The claim says the stop memory is "inert". The independent PI model shows the stop bound does bind, on 93 of 115 passes, but in the wrong frame: the inlet is read after the stop. A fix to the stop memory alone removes only 14 of the 54 starts.
- **k2-1.** The +52 % is mostly a transient from a cold start. From a warm start the partial level settles at +0.28 kW, which is on the loop's own 10 % deadband. The floor level collapsing to about 3.1–3.5 kW appears in both models.
- **k2-4.** The failed displace also reaches the pump at the next step boundary where the plan's displace changes, not only at the next cycle.
- **k2-5.** Staleness ends at the next step boundary, so it lasts at most one step (15 min).
- **k2-8.** The bias is a rounding effect that appears for any rising power curve. A convex curve makes it larger: +12.4 % in the independent model.

## Test-gap mutations
None of the 19 is a test-gap claim.
- **k1-2.** Mutating `<` to `<=` at `duty_legs.py:226` is caught by `features_plan` (12 FAILs).
- **k2-9.** The finder's loosening at `duty_switch.py:734` is caught by `features_plan`.

## Files
- `verdicts.jsonl`: one line per finding.
- `harnesses/<A-E>/`: the independent harnesses. Run each from the baseline root with `PYTHONPATH=tests/hastub`.
  - `harnesses/B/D16-k2-9.py` imports the finder's `m3_rig`, for install setup only, so overlay `r12pre/find/D16-k2`'s `dev/` first.
