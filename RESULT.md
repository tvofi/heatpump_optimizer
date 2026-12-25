VERDICT: FAIL abl.py arm also: AssertionError at abl.py:261, optimizer.py snippet count 0 (expected 1)
head=0df8f2b16d886dc87c9c188f9ba2ad0d33484386
code=5f6677e94466c3f189ac0ae757a71247515af5a9
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
Decision: which head of batch D2 is kept.

Commands (rc and seconds):
- d2_late/run.sh abl python3 TI 1 new also from: rc=1 seconds=324
  arms: base finished; new finished (rows-new vs rows-base: 68 rows); also FAILED; from NOT RUN

Run log tail:
    | ### rows-new against rows-base: rows 68
    |    moved 0 | sums bill 3384.32 -> 3384.32; over 816.48 -> 816.48; under 0.00 -> 0.00; missed 847.97 -> 847.97; price 13357782.42 -> 13357782.42; cpu 158.15 -> 152.58 | longest solve 15.11
    | Traceback (most recent call last):
    |   File "<home>/heatpump_optimizer/d2_late/abl.py", line 261, in <module>
    |     assert s.count(old) == 1, (part, path, s.count(old), old[:90])
    |            ^^^^^^^^^^^^^^^^^
    | AssertionError: ('also', '<tmp>/p-also/custom_components/heatpump_optimizer/optimizer.py', 0, 'def _latest_charges(opt: HeatPumpOptimizer, h: _Horizon, limits: PlanLimits, draw_rates: A')

Arm log (d2_late/out/abl-new.txt):
    | ### rows-new against rows-base: rows 68
    |    moved 0 | sums bill 3384.32 -> 3384.32; over 816.48 -> 816.48; under 0.00 -> 0.00; missed 847.97 -> 847.97; price 13357782.42 -> 13357782.42; cpu 158.15 -> 152.58 | longest solve 15.11
    | Traceback (most recent call last):
    |   File "<home>/heatpump_optimizer/d2_late/abl.py", line 261, in <module>
    |     assert s.count(old) == 1, (part, path, s.count(old), old[:90])
    |            ^^^^^^^^^^^^^^^^^
    | AssertionError: ('also', '<tmp>/p-also/custom_components/heatpump_optimizer/optimizer.py', 0, 'def _latest_charges(opt: HeatPumpOptimizer, h: _Horizon, limits: PlanLimits, draw_rates: A')
