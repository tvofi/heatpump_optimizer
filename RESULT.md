done: TEST

The red check rests on a tie, not on a worse plan. `patch.diff` (against 897ad68493, tests/features_surface.py only) gives two houses in the
section a pump that has to run now. No check was loosened: every clause is unchanged. With it the whole script passes, 1460 of 1460, on every kernel tried.

AVX-512: yes (`grep -c avx512f /proc/cpuinfo` = 4, one per core), so no stand-in was needed. The box's hook pins OPENBLAS_CORETYPE=Haswell; each run
sets its own kernel, and threadpoolctl's answer is in each result line. Zen resolves to Haswell; Prescott is reported as Katmai.

## 1. Reproduction (r-*.jsonl, original house, unmoved input)
Objective, and first step in kW. Every arm on a named kernel was run twice, and the twins are identical.

| kernel | head | main = tree before #5026 |
|---|---|---|
| SkylakeX (AVX-512) | 87.048, 0.061 kW, idle_coasting: RED | 87.061, 0.312 kW: green |
| Haswell, Zen | 87.012, 0.381 kW: green | 87.042, 0.578 kW: green |
| Sandybridge | 87.023, 0.621 kW: green | 87.044, 0.584 kW: green |
| Prescott | 87.004, 0.538 kW: green | 87.036, 0.596 kW: green |

Switching off NumPy's own AVX-512 code changes nothing, so the BLAS kernel decides. The pull request's runner was not inspected: that it ran SkylakeX is
inferred from the same check failing with the same reason. On this house main and the tree before #5026 give identical numbers.

## 2. How flat (d-*.jsonl, flat.txt; 13 draws: the unmoved input and 12 moved by up to 1e-6 in price and 0.01 K in the room)

| tree | check holds: SkylakeX / Haswell / Sandybridge / Prescott | best plan with first step off, minus best with it on |
|---|---|---|
| head | 11 / 13 / 11 / 12 of 13 | mean +0.008 (SkylakeX), +0.014 (Haswell); range -0.048 to +0.061 |
| main | 12 / 13 / 13 / 12 of 13 | mean +0.007, +0.008; range -0.024 to +0.038 |
| before #5026 | the same as main | the same as main |

"Best" is the best this solver found: free, first step forced off, forced to 0.3 kW or more. Forced arms ran on SkylakeX and Haswell.

## 3. Verdict: TEST
- The sign of the gap changes between draws. The gap is about 0.01; one unmoved input spreads by 0.044 between kernels on the head.
- The head ships no worse plan here. Its mean objective less main's is +0.004, +0.005, -0.005 and 0.000 (SkylakeX, Haswell, Sandybridge, Prescott),
  against a spread of about 0.2 between draws. On the unmoved input the head is lower on all four kernels.
- main fails the same check on 2 of 52 draws, the head on 5 of 52. Restoring #5026's starts would not cure it.

## 4. The house (n-*.jsonl, s1-*, s2-*)
Same house, (-6.0, 18.6), two zones, no valve, 500 L, same setback and prices, with `max_electrical_power=1.35`. Colder or warmer houses alone stayed ties
(s1-*): with spare pump capacity one step can always wait. At 1.35 kW it cannot.
- Leaving out the first step costs 9.65 to 10.64, against 1.38 between draws and nothing between kernels.
- Both checks on this house hold on 13 of 13 draws, on four kernels, on the head and on main. The first step is always 1.35 kW.
- It heats at 3.0 with the upper floor at 18.56 after the step, for the 18.0 minimum. The kept plan's lowest upper-floor temperature is 17.96: the pump only just suffices.
- `_why_far` and `_why_opt` are used by no check after these two; `_why_floor` is reused once and stays valid. The comment is corrected.

Mutants in slot_drivers.judge_runs (mutants.diff, sec-mut*.jsonl), all red in the repaired check: the run not taken out; the rises' sign turned; the floor
named only when nothing rises.

## 5. The rest of the section (section.txt, sec-*.jsonl, tie-*.jsonl, cs*.jsonl, cold-*.jsonl)
- One more tie: the cold house (-10.0, 19.5). First step off minus free ran from -0.33 to +0.17, mean about 0. It never went red here (least first step 0.90 kW),
  but an idle first step would raise a KeyError and stop the script. Cured in the same patch with `max_electrical_power=2.2`: the gap is now 1.80 to 3.17,
  against 0.22 between draws, and its check is unchanged.
- No tie: the cheap-hour house (gap 1.87, range 0.11, pump at full power) and the pump too small for the coldest day (gap 323). The other solves do not ask that the first step heats.
- Whole section, 22 checks: green on 13 of 13 draws, four kernels, head and main (104 of 104).

Null: the unpatched file in the same section runner on SkylakeX is red in this check (sec-unpatched.jsonl).

## Whole script, final patch (full-*.log): rc 0, ALL 1460 PASSED
head on SkylakeX, Haswell, Sandybridge, Prescott; main on SkylakeX, Haswell.

## Not done
No gate or prepr run, no ruff (not installed here), nothing pushed but this ref. The red history was not read. draft/ holds superseded runs; its README says why.

Commands: scripts/, jobs5.txt (first draft), jobs8-final.txt (final). Return codes: rc.txt.
